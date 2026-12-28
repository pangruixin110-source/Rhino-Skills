import json
from pathlib import Path
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
r=Path('artifacts/south-multifloor-20261105');d=json.load(open(r/'1F-plan.json'));outer=unary_union([Polygon(p['outer']) for p in d['slabs']]);rest=box(0,0,168200,118800).difference(outer);parts=[rest] if rest.geom_type=='Polygon' else list(rest.geoms)
json.dump([{'layer':'场地-其他面域','role':'site_infill','polygons':[{'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]} for p in parts]}],open(r/'site-plan.json','w'));print(rest.area/1e6)
