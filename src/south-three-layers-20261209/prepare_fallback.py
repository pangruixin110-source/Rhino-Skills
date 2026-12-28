from pathlib import Path
import json
from shapely.geometry import Polygon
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
   out.append(dict(floor=fl,component=i,profile=j,z=lv['z0'],dz=lv['z1']-lv['z0'],origin=row['origin'],arcs=row['arcs'],options=opts,area=g.area))
(w/'fallback-input.json').write_text(json.dumps(out))
print(len(out))
