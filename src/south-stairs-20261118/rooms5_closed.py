import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,mapping,box
from shapely.ops import unary_union
from shapely import make_valid,set_precision
r=Path(__file__).resolve().parent;p=json.load(open(r.parent/'south-fourth-correction-20261117/final-plan.json'));zs=p['5F']['zones'];sh=[]
for z in zs:
 for w in z['walls']:
  lv=min(w['levels'],key=lambda v:v['z0'])
  for x in lv['polygons']:sh.append(make_valid(Polygon(x['outer'],x['holes'])))
 for d in z['doors']:
  if isinstance(d,list) and len(d)>=2:sh.append(LineString(d).buffer(140,cap_style='square'))
 for d in z['sliding']:
  pass
 for w in z['windows']:sh.append(Polygon(w['outer'],w['holes']))
cs=json.load(open(r/'stair-clusters-draft.json'))
for c in cs:
 if c['floor']=='5F':sh.append(box(*c['bbox']).buffer(150))
w=unary_union(sh).buffer(1,join_style='mitre').buffer(-1,join_style='mitre');ps=[w] if w.geom_type=='Polygon' else list(w.geoms);rooms=[Polygon(h) for p in ps if p.geom_type=='Polygon' for h in p.interiors if Polygon(h).area>1e6];rows=[{'index':i,'area':x.area,'polygon':mapping(x)} for i,x in enumerate(rooms)];(r/'rooms5-closed.json').write_text(json.dumps(rows));cs=json.load(open(r/'stair-clusters-draft.json'))
for c in cs:
 if c['floor']=='5F' and c['cluster']in [2,4,5,6,7,8,21]:
  b=box(*c['bbox']);print(c['cluster'],sorted([(round(x.distance(b)),i,round(x.area/1e6,1)) for i,x in enumerate(rooms)])[:5])
print('rooms',len(rooms))
