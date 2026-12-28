import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize,nearest_points
from shapely import set_precision
r=Path('artifacts/south-newcad-20261105');sup=json.load(open(r/'slab-supplements.json'));out={}
def ps(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for q in getattr(g,'geoms',[]) for p in ps(q)]
for f in ['3F','4F']:
 base=unary_union([Polygon(q['outer'],q['holes']) for q in sup[f]['final']]);src=json.load(open(r/(f+'-source.json')));rails=[LineString(q['points']) for q in src['items'] if q['role']=='railing'];target=[rails[12],rails[13]];connect=[]
 for l in target:
  for point in [Point(l.coords[0]),Point(l.coords[-1])]:
   if not base.covers(point):
    q=nearest_points(point,base)[1]
    if .01<point.distance(q)<2000:connect.append(LineString([point,q]))
 network=unary_union([set_precision(q,.05) for q in [base.boundary]+target+connect]);regs=list(polygonize(network));holes=unary_union([Polygon(h) for q in json.load(open(r/(f+'-plan.json')))['slabs'] for h in q['holes']]);regions=[q.difference(base).difference(holes) for q in regs if q.area>10000 and q.difference(base).area>q.area*.99 and q.boundary.intersection(unary_union([set_precision(x,.05) for x in target])).length>100];patch=unary_union(regions);parts=[q for q in ps(patch) if q.area>10000];ser=lambda q:{'outer':list(q.exterior.coords),'holes':[list(h.coords) for h in q.interiors]};out[f]={'base':sup[f]['base'],'patches':[ser(q) for q in parts],'added_area_m2':sum(q.area for q in parts)/1e6,'basis':'Actual 3F/4F connecting-railing path, closed onto adjacent floor boundary; explicit courtyard holes excluded'};final=unary_union([base]+parts);print(f,'added',out[f]['added_area_m2'],'parts',len(parts),'residual_target_rail_mm',[q.difference(final.buffer(150)).length for q in target]);sup[f]['final']=[ser(q) for q in ps(final)];sup[f]['patches']+=out[f]['patches'];sup[f]['added_area_m2']+=out[f]['added_area_m2']
json.dump(out,open(r/'connector-patches.json','w'),ensure_ascii=False,indent=2);json.dump(sup,open(r/'slab-supplements.json','w'),ensure_ascii=False,indent=2)
