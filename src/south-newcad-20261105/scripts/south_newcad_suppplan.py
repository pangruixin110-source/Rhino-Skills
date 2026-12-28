import json
from pathlib import Path
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
from shapely import set_precision
old=Path('artifacts/south-multifloor-20261105');r=Path('artifacts/south-newcad-20261105');repair=json.load(open('artifacts/south-repair-20261105/repair-plan.json'));out={}
def parts(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for q in getattr(g,'geoms',[]) for p in parts(q)]
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]}
for f in ['3F','4F','5F','6F']:
 p=json.load(open(r/(f+'-plan.json')));base=set_precision(unary_union([Polygon(q['outer'],q['holes']) for q in p['slabs']]),.05);holes=unary_union([Polygon(h) for q in p['slabs'] for h in q['holes']]);supports=[]
 # The left drawing explicitly shows the dormitory balcony line at Y=103516.75–103516.8.
 d=json.load(open(r/'dorm-delta.json'))[f];mx=min(x['bounds'][0] for x in d['wall_overlap']);xx=max(x['bounds'][2] for x in d['wall_overlap']);yy=max(x['bounds'][3] for x in d['wall_overlap']);supports.append(box(mx,102716.75,xx,yy))
 if f in ['3F','4F','5F']:
  previous=json.load(open(old/(f+'-plan.json')));foot=unary_union([Polygon(q['outer'],q['holes']) for q in previous['slabs']])
  if f=='5F':foot=unary_union([foot]+[Polygon(q['outer'],q['holes']) for q in repair[f]['patches']])
  # Only reuse the previously verified outer walkway / pavilion region whose left-plan geometry is unchanged.
  clip=box(45000 if f=='5F' else 70000,30000 if f=='5F' else 45000,105000,104000);supports.append(foot.intersection(clip))
 candidate=set_precision(unary_union(supports),.05).difference(base).difference(set_precision(holes,.05));patches=[q for q in parts(candidate) if q.area>10000 and not q.buffer(-1).is_empty];patch=unary_union(patches);final=unary_union([base,patch]);out[f]={'base':p['z'],'patches':[ser(q) for q in patches],'added_area_m2':patch.area/1e6,'basis':'Latest independent slab remains primary; actual same-floor dorm balcony outer rail and unchanged pavilion/walkway boundary supplement missing support; original slab openings excluded','final':[ser(q) for q in parts(final)]};print(f,'add',patch.area/1e6,'parts',len(patches))
json.dump(out,open(r/'slab-supplements.json','w'),ensure_ascii=False,indent=2)
