import json,itertools,math
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'grand-plan.json').read_text());parts=[]
for c in J['cells']:
 for p in c['polygons']:
  q=Polygon(p['outer'],p['holes'])
  if q.area>.01:parts.append((q,c['top'],c['role']))
def lines(g):return []if g.is_empty else[g]if g.geom_type=='LineString'else[l for q in getattr(g,'geoms',[])for l in lines(q)]
faces=[]
for p,z,role in parts:faces.append({'kind':'tread','role':role,'z':z,'outer':[[x,y,z]for x,y in p.exterior.coords],'holes':[[[x,y,z]for x,y in h.coords]for h in p.interiors]})
for (a,za,ra),(b,zb,rb)in itertools.combinations(parts,2):
 if abs(za-zb)<.001:continue
 # source quantization grid agrees within 0.001mm. Snap only numerical coincidences.
 common=a.boundary.intersection(b.boundary)
 for l in lines(common):
  for p,q in zip(l.coords,list(l.coords)[1:]):
   if math.dist(p,q)>.01:faces.append({'kind':'riser','role':ra+'|'+rb,'outer':[[*p,za],[*q,za],[*q,zb],[*p,zb],[*p,za]],'holes':[]})
# Exposed last tread fronts connect to the playground; no underside or lateral closure.
for p,z,role in parts:
 if role=='upper-entry':
  e=p.boundary.intersection(LineString([[-5000,-4800],[30000,-4800]]));upper=8600
 elif role.startswith('lower-')and z==4952:
  e=p.boundary.intersection(LineString([[-5000,8550.038],[30000,8550.038]]));upper=4800
 else:continue
 for l in lines(e):
  for a,b in zip(l.coords,list(l.coords)[1:]):
   if math.dist(a,b)>.01:faces.append({'kind':'riser','role':'end-connection','outer':[[*a,z],[*b,z],[*b,upper],[*a,upper],[*a,z]],'holes':[]})
(W/'grand-surfaces.json').write_text(json.dumps({'basis':J['basis'],'faces':faces,'alignment':J['z_alignment']},ensure_ascii=False));print('faces',len(faces),'treads',sum(x['kind']=='tread'for x in faces),'risers',sum(x['kind']=='riser'for x in faces))
