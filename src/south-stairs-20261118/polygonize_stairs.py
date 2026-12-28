import json
from pathlib import Path
from shapely import set_precision
from shapely.geometry import LineString,mapping
from shapely.ops import unary_union,polygonize
r=Path(__file__).resolve().parent;cs=json.loads((r/'stair-clusters-draft.json').read_text());out=[]
for c in cs:
 lines=[LineString(p) for p in c['points'] if len(p)>1];polys=list(polygonize(unary_union([set_precision(l,.5) for l in lines])));polys=[p for p in polys if p.area>1000]
 out.append({**{k:v for k,v in c.items() if k!='points'},'cells':[mapping(p) for p in polys]})
print([(x['floor'],x['cluster'],len(x['cells'])) for x in out]);(r/'stair-cells.json').write_text(json.dumps(out,ensure_ascii=False))
