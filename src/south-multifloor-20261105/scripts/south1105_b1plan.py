import json
from pathlib import Path
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
r=Path('artifacts/south-multifloor-20261105');p=r/'B1-plan.json';d=json.load(open(p));w=unary_union([Polygon(p['outer'],p['holes']) for c in d['components'] for p in c['levels'][-1]['polygons']]);g=w.buffer(8000,join_style='mitre').buffer(-8000,join_style='mitre');parts=[g] if g.geom_type=='Polygon' else [x for x in g.geoms if x.geom_type=='Polygon'];g=unary_union([Polygon(x.exterior) for x in parts]).intersection(box(0,0,168200,118800));parts=[g] if g.geom_type=='Polygon' else list(g.geoms)
d['slabs']=[{'outer':list(x.exterior.coords),'holes':[]} for x in parts];d['slab_inferred']=True;d['slab_basis']='B1 right-hand frame contains no slab curve; inferred from basement perimeter walls with entrance gap bridged, following previously approved method.';json.dump(d,open(p,'w'));print(g.area/1e6)
