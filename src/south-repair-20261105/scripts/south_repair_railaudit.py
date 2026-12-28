import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
old=Path('artifacts/south-multifloor-20261105');r=Path('artifacts/south-repair-20261105');d=json.load(open(r/'repair-plan.json'));rows={}
for f in ['2F','5F']:
 p=json.load(open(old/(f+'-plan.json')));g=unary_union([Polygon(x['outer'],x['holes']) for x in p['slabs']+d[f]['patches']]);s=json.load(open(old/(f+'-source.json')));rails=[LineString(x['points']) for x in s['items'] if x['role']=='railing'];bad=[]
 for i,l in enumerate(rails):
  rem=l.difference(g.buffer(150))
  if rem.length>1:bad.append({'index':i,'length_mm':rem.length})
 rows[f]={'added_net_area_m2':sum(Polygon(x['outer'],x['holes']).area for x in d[f]['patches'])/1e6,'rail_runs':len(rails),'unsupported_runs_beyond_150mm':bad,'preserved_void_areas_m2':[Polygon(x['outer'],x['holes']).area/1e6 for x in d[f]['preserved_voids']]}
json.dump(rows,open(r/'rail-support-audit.json','w'),indent=2);print(rows)
