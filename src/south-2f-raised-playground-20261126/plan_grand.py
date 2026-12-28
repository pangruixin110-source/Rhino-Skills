import json,itertools,math
from pathlib import Path
from shapely.geometry import Polygon
w=Path(__file__).resolve().parent;j=json.loads((w/'grand-regions.json').read_text());R={r['index']:r for r in j['regions']};z={};h=160
for k,big in enumerate([3,1,6,9,12]):
 z[big]=8600-3*k*h
 for n,i in enumerate([[14,0],[15,5],[16,8],[17,11],[19,18]][k],1):z[i]=8600-(3*k+n)*h
 for n,i in enumerate([[25,4],[26,7],[27,10],[28,13],[30,29]][k],1):z[i]=8600-(3*k+n)*h
z[21]=6200
for k,i in enumerate([20,24,23,22],1):z[i]=6200-k*h
for k,i in enumerate([31,34,33,32],1):z[i]=6200-k*h
assert set(z)==set(R)
faces=[];parts=[]
for i,r in R.items():
 p=Polygon(r['outer'],r['holes']);parts.append((i,p,z[i]));faces.append({'kind':'tread','region':i,'outer':[[x,y,z[i]]for x,y in r['outer']],'holes':[[[x,y,z[i]]for x,y in ring]for ring in r['holes']]})
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for a in getattr(g,'geoms',[])for q in lines(a)]
for(a,pa,za),(b,pb,zb)in itertools.combinations(parts,2):
 if za==zb:continue
 for l in lines(pa.boundary.intersection(pb.boundary)):
  for p,q in zip(l.coords,list(l.coords)[1:]):
   if math.dist(p,q)>.001:faces.append({'kind':'riser','regions':[a,b],'outer':[[*p,za],[*q,za],[*q,zb],[*p,zb],[*p,za]],'holes':[]})
for i,p,zz in parts:
 if i not in [22,32]:continue
 for a,b in zip(list(p.exterior.coords),list(p.exterior.coords)[1:]):
  if abs(a[1]-8550.0378)<.01 and abs(b[1]-8550.0378)<.01 and math.dist(a,b)>.01:faces.append({'kind':'riser','outer':[[*a,zz],[*b,zz],[*b,5400],[*a,5400],[*a,zz]],'holes':[]})
(w/'grand-surfaces.json').write_text(json.dumps({'basis':j['basis'],'faces':faces,'regions':z,'stage':6200,'riser':h,'lower':5400,'upper':8600},indent=2));print('faces',len(faces),'regions',len(z),'stage6200 riser160')
