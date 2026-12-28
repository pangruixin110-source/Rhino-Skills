from pathlib import Path
import json,importlib.util
from shapely import set_precision
from shapely.geometry import Polygon
from shapely.ops import unary_union
r=Path(__file__).resolve().parent
p=json.loads((r.parent/'revision2/dorm-build-plan.json').read_text())
d=json.loads((r.parent/'revision2/drops-plan.json').read_text())
grid=.001
def polys(g):
 return [g] if g.geom_type=='Polygon' and not g.is_empty else [q for h in getattr(g,'geoms',[]) for q in polys(h)]
def shape(rows,offset=(0,0)):
 x,y=offset
 return set_precision(unary_union([Polygon([(u+x,v+y) for u,v in a['outer']], [[(u+x,v+y) for u,v in h] for h in a['holes']]) for a in rows]),grid)
def dump(g):
 return [{'outer':list(a.exterior.coords),'holes':[list(h.coords) for h in a.interiors]} for a in polys(g) if a.area>.001]
m=Path.home()/'.codex/skills/rhino-planar-solids/scripts/plan_stages.py'
spec=importlib.util.spec_from_file_location('stages',m);st=importlib.util.module_from_spec(spec);spec.loader.exec_module(st)
orig=p['components']
assert len(orig)==1
o=orig[0]['origin']
old=orig[0]['stage']['levels']
base=[(lv['z0'],lv['z1'],shape(lv['polygons'],o)) for lv in old]
full=base[-1][-1]
drop=shape(d['drop']);web=shape(d['web'])
levels=list(d['levels'])
roof=shape(d['site']).difference(shape(p['stairs_holes']))
(r/'roof-plan.json').write_text(json.dumps(dict(outline=dump(roof),stair_shafts=p['stairs_holes'],area=roof.area)))
def pick(g):
 return [[point.x,point.y] for a in polys(g) if a.area>10 for point in [a.representative_point()]]
out={}
for i,fl in enumerate(levels):
 z=d['levels'][fl]['z']
 flnext=levels[i+1] if i+1<len(levels) else 'RF'
 if flnext=='RF':
  cover=roof
  lowtop=Polygon()
  hightop=full.intersection(cover)
 else:
  upper=d['levels'][flnext]
  # Actual next-storey slab at its lowest band and highest band, including the connecting web.
  lowtop=full.intersection(shape(upper['stage']['levels'][0]['polygons'],upper['origin']))
  hightop=full.intersection(shape(upper['stage']['levels'][-1]['polygons'],upper['origin'])).difference(lowtop)
 downward=full.intersection(drop)
 unchanged_top=full.difference(lowtop.union(hightop))
 bands=[(-200,0,downward),*base[:-1],(2400,3250,full),(3250,3300,full.difference(lowtop)),(3300,3450,hightop)]
 stage=st.plan_stages([dict(z0=a,z1=b,polygons=dump(g)) for a,b,g in bands])
 ox,oy=full.bounds[:2]
 for lv in stage['levels']+stage['caps']:
  for poly in lv['polygons']:
   poly['outer']=[[x-ox,y-oy] for x,y in poly['outer']]
   poly['holes']=[[[x-ox,y-oy] for x,y in ring] for ring in poly['holes']]
 out[fl]=dict(z=z,origin=[ox,oy],stage=stage,top_low=pick(lowtop),top_high=pick(hightop),top_uncovered=pick(unchanged_top),
              under_low=pick(downward),under_high=pick(full.difference(drop)),area_down=downward.area,area_trimmed=lowtop.area,area_extended=hightop.area)
(r/'wall-plan.json').write_text(json.dumps(out,ensure_ascii=False))
print({fl:[round(d[u]/1e6,3) for u in ('area_down','area_trimmed','area_extended')] for fl,d in out.items()})
