import json,itertools,math
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'cad-3F-regions.json').read_text());regions={r['index']:r for r in J['regions']};z={};h=190
# Five three-rise seating transitions followed by the five-rise L-shaped lower flight.
# The CAD's eight closed subdivisions in the stage apron are kept as platform seams;
# they do not introduce invented rises or change the CAD outline.
for k,big in enumerate([0,3,6,9,12]):
 z[big]=8600-k*3*h
 for offset,idx in enumerate([[1,2],[4,5],[7,8],[10,11],[13,14]][k],1):z[idx]=8600-(k*3+offset)*h
 for offset,idx in enumerate([[45,44],[43,42],[40,39],[37,36],[34,33]][k],1):z[idx]=8600-(k*3+offset)*h
z[15]=5750
for idx in [16,17,18,19,28,29,30,31]:z[idx]=5750
for k,idx in enumerate([20,21,22,23],1):z[idx]=5750-k*h
for k,idx in enumerate([27,26,25,24],1):z[idx]=5750-k*h
assert set(z)==set(regions),(set(z)^set(regions))
parts=[];faces=[]
for i,r in regions.items():
 p=Polygon(r['outer'],r['holes']);parts.append((i,p,z[i]));faces.append({'kind':'tread','region':i,'z':z[i],'outer':[[x,y,z[i]]for x,y in r['outer']],'holes':[[[x,y,z[i]]for x,y in q]for q in r['holes']]})
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for x in getattr(g,'geoms',[])for q in lines(x)]
for(a,pa,za),(b,pb,zb)in itertools.combinations(parts,2):
 if za==zb:continue
 for l in lines(pa.boundary.intersection(pb.boundary)):
  for p,q in zip(l.coords,list(l.coords)[1:]):
   if math.dist(p,q)>.001:faces.append({'kind':'riser','regions':[a,b],'outer':[[*p,za],[*q,za],[*q,zb],[*p,zb],[*p,za]],'holes':[]})
# Last four tread bands end at the playground: the fifth rise is the floor transition.
for i,p,zz in parts:
 if i not in [23,24]:continue
 for l in lines(p.boundary.intersection(LineString([[-5000,8550.0378],[30000,8550.0378]]))):pass
 # Select exact source boundary edges at the stage front, without a guessed station.
 for a,b in zip(list(p.exterior.coords),list(p.exterior.coords)[1:]):
  if abs(a[1]-8550.0378)<.01 and abs(b[1]-8550.0378)<.01 and math.dist(a,b)>.01:faces.append({'kind':'riser','regions':[i,'ground'],'outer':[[*a,zz],[*b,zz],[*b,4800],[*a,4800],[*a,zz]],'holes':[]})
(W/'grand-surfaces.json').write_text(json.dumps({'basis':J['basis'],'faces':faces,'regions':dict((str(i),z[i])for i in sorted(z)),'riser':190,'stage':5750,'big_riser':570,'lower':4800,'upper':8600,'platform_subdivisions':[16,17,18,19,28,29,30,31]},ensure_ascii=False,indent=2));print('faces',len(faces),'CADregions',len(z),'new_riser190 stage5750')
