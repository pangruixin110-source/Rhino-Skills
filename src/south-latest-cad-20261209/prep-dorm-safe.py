import json
from pathlib import Path
from shapely.geometry import Polygon,box
from shapely import set_precision
w=Path.cwd();p=json.loads((w/'dorm-coordinated-plan.json').read_text())
def parts(g):
 if g.geom_type=='Polygon':return [] if g.is_empty else [g]
 return [t for q in getattr(g,'geoms',[]) for t in parts(q)]
def pack(g):
 return [dict(outer=list(t.exterior.coords),holes=[list(h.coords) for h in t.interiors]) for t in parts(g) if t.area>.025]
result={}
for fl,row in p.items():
 out=[]
 for lv in row['stage']['levels']:
  for q in lv['polygons']:
   g=Polygon(q['outer'],q['holes'])
   if g.area<.025:continue
   options=[[q]]
   for step in (.001,.01,.05):
    h=set_precision(g,step).buffer(step,join_style=2).buffer(-step,join_style=2)
    if h.symmetric_difference(g).area<=max(3,g.area*.00003):options.append(pack(h))
   for n in (4,10):
    ax,ay,bx,by=g.bounds
    pp=[]
    for i in range(n):
     c=box(ax+(bx-ax)*i/n,ay-1,ax+(bx-ax)*(i+1)/n,by+1)
     pp.extend(pack(set_precision(g.intersection(c),.001)))
    options.append(pp)
   out.append(dict(z=lv['z0'],dz=lv['z1']-lv['z0'],options=options,area=g.area))
 result[fl]=out
(w/'dorm-safe-profiles.json').write_text(json.dumps(result))
