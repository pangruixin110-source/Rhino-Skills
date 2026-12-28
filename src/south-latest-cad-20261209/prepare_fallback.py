from pathlib import Path
import json
from shapely.geometry import Polygon,box
from shapely import set_precision
w=Path.cwd()
P=json.loads((w/'solid-plan.json').read_text())
q=json.loads((w/'native-wall-report.json').read_text())
out=[]
for error in q['failures']:
 fl,i=error['floor'],error['index'];row=P[fl]['components'][i]
 for lv in row['component']['levels']:
  for j,p in enumerate(lv['polygons']):
   g=Polygon(p['outer'],p['holes'])
   opts=[dict(step=0,polys=[p],delta=0)]
   for step in (.001,.01,.05,.10):
    g2=set_precision(g,step).buffer(step,join_style=2).buffer(-step,join_style=2).simplify(step,preserve_topology=True)
    delta=g2.symmetric_difference(g).area
    parts=[g2] if g2.geom_type=='Polygon' else list(g2.geoms)
    opts.append(dict(step=step,delta=delta,polys=[dict(outer=list(a.exterior.coords),holes=[list(h.coords) for h in a.interiors]) for a in parts if a.geom_type=='Polygon' and a.area>.001]))
   # Partition touching loops without shifting material boundaries.
   gx,gy,hx,hy=g.bounds
   for n in (3,8,18):
    ps=[]
    for k in range(n):
     cut=box(gx+(hx-gx)*k/n,gy-1,gx+(hx-gx)*(k+1)/n,hy+1)
     region=set_precision(g.intersection(cut),.001)
     a=[region] if region.geom_type=='Polygon' else list(region.geoms)
     ps.extend(q for q in a if q.geom_type=='Polygon' and q.area>.001)
    opts.append(dict(step=.001,delta=abs(sum(t.area for t in ps)-g.area),
                     polys=[dict(outer=list(t.exterior.coords),holes=[list(h.coords) for h in t.interiors]) for t in ps]))
   out.append(dict(floor=fl,component=i,profile=j,z=lv['z0'],dz=lv['z1']-lv['z0'],origin=row['origin'],arcs=row['arcs'],options=opts,area=g.area))
(w/'fallback-input.json').write_text(json.dumps(out))
print(len(out))
