from pathlib import Path
import json,numpy as np,itertools,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'cad-plans.json').read_text());rs={r['index']:r for r in J[1]['objects']};dx=json.loads((W/'alignment.json').read_text())['dx'];out={};polys=[]
for key,indices in [('south',[13,11,12]),('middle',[14,15,16]),('north',[18,19,20])]:
 cells=[{'z':4950+i*150,'polygon':rs[n]['points']}for i,n in enumerate(indices)];polys.extend(cells);out[key]={'kind':'short_stair','cells':cells,'lower':4800,'upper':5400,'risers':4,'tread':270}
r=rs[51];foot=Polygon(r['points']);cross=[r for r in J[1]['objects']if r['layer']=='建-墙-砖'and not r['closed']];u=np.diff(np.array(rs[21]['points']),axis=0)[0];u/=np.linalg.norm(u);v=np.array([u[1],-u[0]]);v*=1 if v[0]>0 else-1
for a,b in zip(r['points'],r['points'][1:]):
 q=np.array(b)-a
 if abs(q@v)<.1:cross.append({'points':[a,b]})
st=sorted({round(float(np.array(r['points']).mean(axis=0)@v),5)for r in cross});st[0]=min(np.array(p)@v for p in r['points'])-.00001;st[-1]=max(np.array(p)@v for p in r['points'])+.00001;assert len(st)==37,len(st);cells=[]
for i,(a,b)in enumerate(zip(st,st[1:])):
 p=Polygon([v*a+u*(-200000),v*b+u*(-200000),v*b+u*200000,v*a+u*200000]).intersection(foot);assert p.geom_type=='Polygon';cells.append({'polygon':list(p.exterior.coords),'z':150*(i+1),'kind':'landing'if b-a>500 or i==35 else'tread','depth':b-a})
assert abs(sum(Polygon(c['polygon']).area for c in cells)-foot.area)<.1
out['long']={'kind':'long_stair','cells':cells,'lower':0,'upper':5400,'risers':36,'note':'last 300mm band is upper-floor landing at5400; no extra top rise','stations':st,'U':u.tolist(),'V':v.tolist()}
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for a in getattr(g,'geoms',[])for q in lines(a)]
for name,p in out.items():
 cs=p['cells'];faces=[]
 for c in cs:faces.append({'kind':'tread','outer':[[x+dx,y,c['z']]for x,y in c['polygon']]})
 for a,b in itertools.combinations(cs,2):
  for l in lines(Polygon(a['polygon']).boundary.intersection(Polygon(b['polygon']).boundary)):
   for s,t in zip(l.coords,list(l.coords)[1:]):
    if math.dist(s,t)>.01:faces.append({'kind':'riser','outer':[[s[0]+dx,s[1],a['z']],[t[0]+dx,t[1],a['z']],[t[0]+dx,t[1],b['z']],[s[0]+dx,s[1],b['z']],[s[0]+dx,s[1],a['z']]]})
 if name!='long':
  for c,z0,z1,side in [(cs[0],4800,4950,'min'),(cs[-1],5250,5400,'max')]:
   ring=c['polygon'];x=(min if side=='min'else max)(p[0]for p in ring)
   for a,b in zip(ring,ring[1:]):
    if abs(a[0]-x)<.001 and abs(b[0]-x)<.001:faces.append({'kind':'riser','outer':[[a[0]+dx,a[1],z0],[b[0]+dx,b[1],z0],[b[0]+dx,b[1],z1],[a[0]+dx,a[1],z1],[a[0]+dx,a[1],z0]]})
 else:
  for a,b in zip(r['points'],r['points'][1:]):
   if abs(np.array(a)@v-st[0])<.1 and abs(np.array(b)@v-st[0])<.1:faces.append({'kind':'riser','outer':[[a[0]+dx,a[1],0],[b[0]+dx,b[1],0],[b[0]+dx,b[1],150],[a[0]+dx,a[1],150],[a[0]+dx,a[1],0]]})
 p['faces']=faces
ramp=rs[17]['points'];xmin=min(p[0]for p in ramp);xmax=max(p[0]for p in ramp);out['ramp']={'kind':'ramp','outer':[[x+dx,y,4800+(x-xmin)*600/(xmax-xmin)]for x,y in ramp],'thickness':120,'slope':600/(xmax-xmin),'lower':4800,'upper':5400}
# Exact CAD common edge portions, clipped at actual stair/ramp mouths; buffer thickness goes into the raised plate.
rr={r['index']:r for r in J[0]['objects']};a=rr[8]['points'];right=Polygon(rr[7]['points']);chains=[[[80547.7918728569,49915.5246727],a[1],a[2],[93612.61608869559,72915.5214290386]],[[93612.61608869559,75566.77292674175],a[5],a[6],a[7],a[8]],[a[10],a[11],a[12],[100301.58446339564,a[13][1]]],[[79259.04604306561,34391.48966262769],a[35]],[a[37],a[38]]];strips=[]
for chain in chains:
 for p,q in zip(chain,chain[1:]):
  l=LineString([p,q]);aa=l.buffer(120,single_sided=True,join_style=2);bb=l.buffer(-120,single_sided=True,join_style=2);selected=max([aa,bb],key=lambda p:p.intersection(right).area);clipped=selected.intersection(right)
  print('wall segment',round(l.length,2),round(clipped.area/120,2))
  if not clipped.is_empty:strips.append(clipped)
wall=unary_union(strips);ws=[wall]if wall.geom_type=='Polygon'else list(wall.geoms);out['closure_walls']={'thickness':120,'bottom':4800,'top':5280,'polygons':[{'outer':[[x+dx,y]for x,y in p.exterior.coords],'holes':[[[x+dx,y]for x,y in h.coords]for h in p.interiors]}for p in ws if p.area>.01],'area':wall.area,'shared_edge_length':sum(LineString(c).length for c in chains)}
(W/'connection-plans.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print({n:{k:v for k,v in r.items()if k in ['lower','upper','risers','slope','shared_edge_length','area']}for n,r in out.items()})
