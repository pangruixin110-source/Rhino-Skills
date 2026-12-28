from pathlib import Path
import json,math,itertools,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import set_precision
W=Path(__file__).resolve().parent;R=W.parent/'south-2f-raised-playground-20261126';C=json.loads((R/'connection-plans.json').read_text());GR=json.loads((R/'grand-regions.json').read_text());GZ=json.loads((R/'grand-surfaces.json').read_text());dx=json.loads((R/'alignment.json').read_text())['dx'];B=GR['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V']);out={'dx':dx,'assemblies':{},'finish':[],'grand':{}}
# Exact CAD cross sections; callbacks will feed the original StairLayout.SidePoint.
CAD={r['index']:r for r in json.loads((R/'cad-plans.json').read_text())[1]['objects']}
for key in ['south','middle','north','long']:
 p=C[key];cs=p['cells']
 if key=='long':
  vv=np.array(p['V']);uu=np.array(p['U']);st=p['stations'];raw=[r for r in CAD.values()if r['layer']=='建-墙-砖'and not r['closed']];sections=[];ring=CAD[51]['points']
  for a,b in zip(ring,ring[1:]):
   if abs((np.array(b)-a)@vv)<.1:raw.append({'points':[a,b]})
  for r in sorted(raw,key=lambda r:np.array(r['points']).mean(axis=0)@vv):
   pts=sorted(r['points'],key=lambda a:np.array(a)@uu);s=float(np.array(r['points']).mean(axis=0)@vv)-st[0];sections.append({'s':s,'a':[pts[0][0]+dx,pts[0][1]],'b':[pts[-1][0]+dx,pts[-1][1]]})
  sections[0]['s']=0;sections[-1]['s']=st[-1]-st[0];cells=[{'s0':a-st[0],'s1':b-st[0],'z':c['z'],'rest':c['kind']=='landing'}for a,b,c in zip(st,st[1:],cs)];cells[0]['s0']=0;cells[-1]['s1']=sections[-1]['s'];width=math.dist(sections[0]['a'],sections[0]['b'])
 else:
  xmin=min(q[0]for c in cs for q in c['polygon']);xmax=max(q[0]for c in cs for q in c['polygon']);ymin=max(min(q[1]for q in c['polygon'])for c in cs);ymax=min(max(q[1]for q in c['polygon'])for c in cs);sections=[{'s':270*i,'a':[xmin+270*i+dx,ymin],'b':[xmin+270*i+dx,ymax]}for i in range(4)];cells=[{'s0':270*i,'s1':270*(i+1),'z':c['z'],'rest':False}for i,c in enumerate(cs)];width=ymax-ymin
 out['assemblies'][key]={'sections':sections,'cells':cells,'base':p['lower'],'upper':p['upper'],'riser':150,'width':width,'beam_thickness':120,'terminal_riser':key!='long'}
# Offset only a selected nose edge, intersecting its shifted support line with the unchanged side edges.
def offset_selected(poly,flags):
 p=orient(poly.simplify(.00001,preserve_topology=True),1);ps=list(p.exterior.coords)[:-1];edges=[]
 for i,(a,b)in enumerate(zip(ps,ps[1:]+ps[:1])):
  a=np.array(a);b=np.array(b);d=b-a;d/=np.linalg.norm(d);n=np.array([d[1],-d[0]]);mid=(a+b)/2;off=10 if flags(mid,n,a,b) else 0;edges.append((a+n*off,d,off))
 result=[]
 for i in range(len(ps)):
  a,d,_=edges[i-1];b,e,_=edges[i];cross=d[0]*e[1]-d[1]*e[0]
  if abs(cross)<1e-9:result.append((b if edges[i][2]else a+(np.array(ps[i])-a)@d*d).tolist())
  else:
   t=((b-a)[0]*e[1]-(b-a)[1]*e[0])/cross;result.append((a+d*t).tolist())
 result.append(result[0]);q=Polygon(result);assert q.is_valid and q.area>=p.area-.1,(q.is_valid,q.area,p.area);return q,[i for i,e in enumerate(edges)if e[2]]
# Long stair nose points down the route (-V). All cells include landings; skins are additive +10.
vv=np.array(C['long']['V'])
for k,c in enumerate(C['long']['cells']):
 p=Polygon([[x+dx,y]for x,y in c['polygon']]);q,edges=offset_selected(p,lambda mid,n,a,b:n@vv<-.9);out['finish'].append({'assembly':'long','cell':k,'base_z':c['z'],'top_z':c['z']+10,'outer':list(q.exterior.coords),'base_outer':list(p.exterior.coords),'nose_edges':edges,'area':q.area,'base_area':p.area})
# Grand: preserve exact source polygons, extending only boundaries toward the next lower tread.
regions={r['index']:r for r in GR['regions']};zs={int(k):v for k,v in GZ['regions'].items()};polys={i:Polygon(r['outer'],r['holes'])for i,r in regions.items()};main={3,1,6,9,12,14,0,15,5,16,8,17,11,19,18,25,4,26,7,27,10,28,13,30,29}
def world(r):return[(float((O+U*x+V*y)[0]+dx),float((O+U*x+V*y)[1]))for x,y in r]
for i,p in polys.items():
 lower=unary_union([q.boundary for j,q in polys.items()if zs[j]<zs[i]]);isMain=i in main
 def front(mid,n,a,b):
  if isMain:return n[1]>.9 and lower.distance(Point(mid))<.001
  if lower.distance(Point(mid))<.001:return True
  return i in [22,32]and abs(a[1]-8550.0378)<.01 and abs(b[1]-8550.0378)<.01 and n[1]>.9
 q,e=offset_selected(p,front);out['finish'].append({'assembly':'grand','cell':i,'base_z':zs[i],'top_z':zs[i]+10,'outer':world(q.exterior.coords),'base_outer':world(p.exterior.coords),'nose_edges':e,'area':q.area,'base_area':p.area})
# Side panels cover the beam envelope, not the whole space down to the ground.
P=unary_union([set_precision(p,.00001)for p in polys.values()]);boundary=P.exterior;faces=[]
for i,p in polys.items():
 inter=set_precision(p,.00001).boundary.intersection(boundary)
 def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for g2 in getattr(g,'geoms',[])for q in lines(g2)]
 for l in lines(inter):
  for a,b in zip(l.coords,list(l.coords)[1:]):
   if math.dist(a,b)<.001:continue
   def low(v):return min(zs[j]for j,q in polys.items()if q.distance(Point(v))<.001)-120
   aa,bb=world([a,b]);faces.append({'region':i,'outer':[[*aa,zs[i]],[*bb,zs[i]],[*bb,low(b)],[*aa,low(a)],[*aa,zs[i]]]})
out['grand']={'side_faces':faces,'base_faces':GZ['faces'],'basis':B,'beam_thickness':120,'regions':zs,'note':'CAD adapter reuses original source planar welding/joining and prism; bottom remains open'}
(W/'plans.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('Source layouts',len(out['assemblies']),'finish solids',len(out['finish']),'grand side faces',len(faces))
