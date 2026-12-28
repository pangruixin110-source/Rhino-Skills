from pathlib import Path
import json,math,itertools,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize,snap
from shapely import set_precision
W=Path(__file__).resolve().parent;J=json.loads((W/'cad-plans.json').read_text());dx=.04299509665;out={'assemblies':{},'unchanged_keys':['south','north','long'],'dx':dx}
def record(key,floor,cells,kind,lower,upper):out['assemblies'][key]={'floor':floor,'kind':kind,'lower':lower,'upper':upper,'cells':cells}
# GF actual900-wide central bands and 300-wide side subdivisions.
rows=[r for r in J[4]['objects']if r['layer']=='建-墙-砖'];ls=[LineString(r['points'])for r in rows];by={r['index']:r for r in rows};ends=[by[i]['points'][-1]for i in [43,44,45,46,47,48,49,50,51,272]];ls.append(LineString([min(ends),max(ends)]));net=unary_union(ls);ps=list(polygonize(unary_union(snap(net,net,.001))));cells=[];stairL=[]
for p in ps:
 if p.area<.1:continue
 p=set_precision(p,.001)
 x,y=p.representative_point().coords[0]
 if x<125000:
  k=min(8,max(0,int((x-120972.79187254+.001)/300)));z=-4300+150*k
  if p.bounds[2]-p.bounds[0]>850:
   band=min(2,max(0,int((x-120972.79187254+.001)/900)));z=[-4000,-3550,-3100][band]
  cells.append({'id':len(cells),'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors],'z':z,'kind':'wide'if p.bounds[2]-p.bounds[0]>850 else'small'})
 else:stairL.append(p)
# Nested L treads: south/east contour is the high end; north/west is low.
stairL.sort(key=lambda p:p.representative_point().y)
# Determine high-to-low order by adjacency distance from the outerCAD43 boundary.
outer43=LineString(by[43]['points']);remaining=list(stairL);rank={};front=[p for p in remaining if p.boundary.intersection(outer43).length>10]
while front:
 for p in front:rank[p.wkb]=len(set(rank.values())) if False else 0
 break
# Each nested polygon has one horizontal edge Y=69016+300*k. Sorting its minimumY gives exact strip order.
stairL.sort(key=lambda p:p.bounds[1]);lc=[]
for i,p in enumerate(stairL):lc.append({'id':i,'outer':list(p.exterior.coords),'holes':[],'z':-3100-150*(i+1)if i<len(stairL)-1 else-4500,'kind':'small'})
record('GF-wide','GF',cells,'open',-4500,-3100);record('GF-L','GF',lc,'open',-4500,-3100)
# 1F garden:9 tread bands plus the complete raised garden platform, filled underneath.
r={x['index']:x for x in J[3]['objects']};x0=r[59]['points'][0][0];x1=r[60]['points'][0][0];y0=r[61]['points'][0][1];ys=[y0+300*k for k in range(10)];cs=[]
for i,(a,b)in enumerate(zip(ys,ys[1:])):cs.append({'id':i,'outer':[[x0,a],[x1,a],[x1,b],[x0,b],[x0,a]],'holes':[],'z':1350-i*150,'kind':'small'})
cs.append({'id':9,'outer':r[73]['points'],'holes':[],'z':1500,'kind':'platform'});record('garden-1F','1F',cs,'filled',0,1500)
# 3F graph and CAD regions are newly extracted; regular150 descending, last350 into5400.
GG=json.loads((W/'grand-regions.json').read_text());B=GG['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V']);R={r['index']:r for r in GG['regions']};zs={}
for k,big in enumerate([3,1,6,9,12]):
 zs[big]=8600-3*k*150
 for n,i in enumerate([[14,0],[15,5],[16,8],[17,11],[19,18]][k],1):zs[i]=8600-(3*k+n)*150
 for n,i in enumerate([[25,4],[26,7],[27,10],[28,13],[30,29]][k],1):zs[i]=8600-(3*k+n)*150
zs[21]=6350
polys={i:set_precision(Polygon(r['outer'],r['holes']),.00001)for i,r in R.items()}
def path(start,allowed):
 order=[];cur=start
 while True:
  nxt=[i for i in allowed if i not in order and polys[cur].boundary.intersection(polys[i].boundary).length>1]
  if not nxt:break
  assert len(nxt)==1,(cur,nxt);cur=nxt[0];order.append(cur)
 return order
left=path(21,[20,24,23,22]);right=path(21,[31,32,33,34]);assert len(left)==len(right)==4
for seq in [left,right]:
 for k,i in enumerate(seq,1):zs[i]=6350-150*k
assert zs.keys()==R.keys()
def world(r):return[[float((O+U*x+V*y)[0]+dx),float((O+U*x+V*y)[1])]for x,y in r]
cs=[{'id':i,'outer':world(R[i]['outer']),'holes':[world(h)for h in R[i]['holes']],'z':zs[i],'kind':'wide'if i in[3,1,6,9,12]else'platform'if i==21 else'small','uv_outer':R[i]['outer']}for i in R]
record('grand-3F','3F',cs,'open',5400,8600);out['assemblies']['grand-3F'].update(basis=B,stage=6350,terminal_cells=[left[-1],right[-1]],terminal_riser=350)
# Add side/riser faces, keeping the specified broad underside open.
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for x in getattr(g,'geoms',[])for q in lines(x)]
for key,a in out['assemblies'].items():
 cs=a['cells'];P=[set_precision(Polygon(c['outer'],c['holes']),.00001)for c in cs];foot=unary_union(P);faces=[];sides=[]
 for i,c in enumerate(cs):faces.append({'kind':'tread','cell':c['id'],'outer':[[*p,c['z']]for p in c['outer']],'holes':[[[*p,c['z']]for p in h]for h in c['holes']]})
 for i,j in itertools.combinations(range(len(cs)),2):
  if cs[i]['z']==cs[j]['z']:continue
  for l in lines(P[i].boundary.intersection(P[j].boundary)):
   for p,q in zip(l.coords,list(l.coords)[1:]):
    if math.dist(p,q)>.001:faces.append({'kind':'riser','outer':[[*p,cs[i]['z']],[*q,cs[i]['z']],[*q,cs[j]['z']],[*p,cs[j]['z']],[*p,cs[i]['z']]],'holes':[]})
 for i,c in enumerate(cs):
  for l in lines(P[i].boundary.intersection(foot.boundary)):
   for p,q in zip(l.coords,list(l.coords)[1:]):
    if math.dist(p,q)<.001:continue
    def low(v):return min(cs[j]['z']for j,p2 in enumerate(P)if p2.distance(Point(v))<.001)-120
    sides.append({'kind':'side_panel','outer':[[*p,c['z']],[*q,c['z']],[*q,low(q)],[*p,low(p)],[*p,c['z']]],'holes':[]})
 a.update(faces=faces,side_faces=sides,foot_area=foot.area)
(W/'stairs-plan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print({k:{'cells':len(a['cells']),'faces':len(a['faces']),'area':a['foot_area'],'range':[min(c['z']for c in a['cells']),max(c['z']for c in a['cells'])]}for k,a in out['assemblies'].items()})
# actual plan inspection
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(12,13))
for c in cells+lc:
 p=Polygon(c['outer']);ax.fill(*p.exterior.xy,alpha=.4);ax.text(p.centroid.x,p.centroid.y,str(c['z']),fontsize=7)
ax.set_aspect('equal');fig.savefig(W/'GF-z-plan.png',dpi=140)
