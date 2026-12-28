import json
from pathlib import Path
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
W=Path(__file__).parent;P=json.load(open(W/'new-plan.json'));out=[]
for fl,plan in P.items():
 full=unary_union([Polygon(p['outer'],p['holes'])for p in plan['full_material']]);holes=[Polygon(h)for p in (list(full.geoms)if full.geom_type=='MultiPolygon'else[full])for h in p.interiors if Polygon(h).area>1e6]
 for h in holes:
  a=h.representative_point()
  for z in[plan['z']+400,plan['z']+1500,plan['wall_top']-1]:out.append({'floor':fl,'point':[a.x,a.y,z],'expected':False,'room_area':h.area})
json.dump(out,open(W/'room-probes.json','w'));print(len(out))
