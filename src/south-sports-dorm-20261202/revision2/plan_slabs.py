from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
import json
r=Path(__file__).resolve().parent
p=json.loads((r/'dorm-plan.json').read_text())
def shape(q):return Polygon(q['outer'],q['holes'])
def shape_list(qq):return unary_union([shape(q) for q in qq])
def polys(g):
    return [g] if g.geom_type=='Polygon' else [p for h in getattr(g,'geoms',[]) for p in polys(h)]
def dump(g):
    return [dict(outer=list(h.exterior.coords),holes=[list(q.coords) for q in h.interiors]) for h in polys(g) if h.area>1]
def surf(q,holes=True):
    return unary_union([Polygon(next(l['points'] for l in face if l['type']=='Outer'),
                         [l['points'] for l in face if holes and l['type']=='Inner']).buffer(0)
                         for face in q['faces'] if any(l['type']=='Outer' for l in face)])
site=shape_list(p['slab'])
stairs=shape_list(p['stairs_holes'])
elevator=shape_list(p['elevator'])
a=json.loads((r.parent/'slab-top-faces.json').read_text())
get=lambda id:next(o for o in a if o['id']==id)
shared=get('52eada88-6c42-45e2-89b1-f0d695a5ffa0')
structure=get('d7c0cf93-b45c-401a-9f16-3867a9ac1853')
# 3F keeps the lower-storey entry holes. Existing shared material outside the former dormitory footprint is carried through exactly.
old_dorm_extent=surf(structure,False)
old_holes=old_dorm_extent.difference(surf(structure))
slabs=[]
for row in [shared,structure]:
    old=surf(row)
    obsolete=old_dorm_extent.difference(site)
    change=unary_union([obsolete,elevator])
    extension=site.difference(unary_union([surf(row,False),old_holes,elevator]))
    slabs.append(dict(floor='3F',source=row['id'],lo=row['lo'],hi=row['hi'],trim=dump(change),add=dump(extension),expected_mm2=old.difference(change).area+extension.area))
for fl in ['4F','5F','6F','RF']:
    for row in [x for x in a if x['layer']=='AI建模::宿舍::楼板' and x['floor']==fl]:
        if fl=='RF':
            old=surf(row,False)
            area=old.difference(stairs)
        else:
            area=site.difference(unary_union([stairs,elevator]))
        slabs.append(dict(floor=fl,source=row['id'],lo=round(row['lo']),hi=round(row['hi']),add=dump(area),expected_mm2=area.area))
p['slabs']=slabs
(r/'dorm-build-plan.json').write_text(json.dumps(p,ensure_ascii=False))
for o in slabs:print(o['floor'],o['source'][:8],round(o['expected_mm2']/1e6,2),len(o['add']))
