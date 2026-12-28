from pathlib import Path
import json,importlib.util
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
w=Path(__file__).resolve().parent
p=json.loads((w/'dorm-build-plan.json').read_text())
def polys(g):return [g] if g.geom_type=='Polygon' else [j for h in getattr(g,'geoms',[]) for j in polys(h)]
def pack(g):return [dict(outer=list(p.exterior.coords),holes=[list(l.coords) for l in p.interiors]) for p in polys(g) if p.area>1]
def un(q):return unary_union([Polygon(v['outer'],v['holes']) for v in q])
def surf(row,holes=True):
 return unary_union([Polygon(next(l['points'] for l in f if l['type']=='Outer'),[l['points'] for l in f if l['type']=='Inner' and holes]).buffer(0) for f in row['faces'] if any(l['type']=='Outer' for l in f)])
src=json.loads((w.parent/'slab-top-faces.json').read_text())
def get(prefix):return next(q for q in src if q['id'].startswith(prefix))
site=un(p['slab']);st=un(p['stairs_holes']);el=un(p['elevator'])
oldbase=surf(get('d7c0cf93'),False)
oldholes=oldbase.difference(surf(get('d7c0cf93')))
x,y=-.20812734,.77292689
def rectangle(a,b,c,d):return box(a+x,b+y,c+x,d+y)
# Paired grey lines are 150 mm apart. Use them as the two faces of the step web.
# Terminate the north drop at the flank partitions. The southern 5 bays span the full south edge.
drop=unary_union([box(81148+x,86000,97848+x,86816.833655),
                  box(84548+x,102816.833669,97848+x,103500)]).intersection(site)
web=unary_union([box(81148+x,86816.833655,97848+x,86966.833655),
                 box(84548+x,102666.833669,97848+x,102816.833669)]).intersection(site)
r=Path.home()/'.codex/skills/rhino-planar-solids/scripts/plan_stages.py'
spec=importlib.util.spec_from_file_location('stages',r);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def plan(g):
 low=g.intersection(drop);edge=g.intersection(web);main=g.difference(drop)
 assert len(polys(g))==1 and low.area>0 and edge.area>0
 origin=g.bounds[:2]
 bands=[{'z0':-350,'z1':-200,'polygons':pack(low.union(edge))},
        {'z0':-200,'z1':-150,'polygons':pack(edge)},
        {'z0':-150,'z1':0,'polygons':pack(main)}]
 out=m.plan_stages(bands)
 for lv in out['levels']+out['caps']:
  for q in lv['polygons']:
   q['outer']=[[x-origin[0],y-origin[1]] for x,y in q['outer']]
   q['holes']=[[[x-origin[0],y-origin[1]] for x,y in l] for l in q['holes']]
 return dict(stage=out,origin=list(origin),full_mm2=g.area,dropped_mm2=low.area,web_mm2=edge.area,drop=pack(low))
levels={'3F':8600,'4F':12200,'5F':15800,'6F':19400}
plans={fl:dict(z=z,**plan(site.difference(el.union(oldholes if fl=='3F' else st)))) for fl,z in levels.items()}
for row in p['furniture']:
 if row['kind'] not in ('阳台柜','空调机位'):continue
 x0,y0,x1,y1=row['bbox']
 assert drop.buffer(.5).covers(box(x0,y0,x1,y1)),(row['kind'],row['bbox'])
out=dict(levels=plans,roof=pack(surf(get('d769f0a4'),False).difference(st)),
         shared_trim=pack(oldbase.union(site)),shared='52eada88-6c42-45e2-89b1-f0d695a5ffa0',
         original_3f_structure=get('d7c0cf93')['id'],furniture=p['furniture'],site=pack(site),
         drop=pack(drop),web=pack(web))
(w/'drops-plan.json').write_text(json.dumps(out,ensure_ascii=False))
print({f:round(v['dropped_mm2']/1e6,3) for f,v in plans.items()},'roof',len(out['roof']))
