import json
from pathlib import Path
from shapely.geometry import Polygon
from shapely import set_precision
w=Path(__file__).parent
p=json.loads((w/'solid-plan.json').read_text())
rows=[]
for x in json.loads((w/'fallback-report.json').read_text()):
 if 'error' not in x:continue
 fl,idx,z,pi=(x[k] for k in ['floor','component','z','profile'])
 row=p[fl]['components'][idx]; lv=next(l for l in row['component']['levels'] if l['z0']==z)
 s=lv['polygons'][pi];g=Polygon(s['outer'],s['holes']);opts=[]
 for step in [.001,.01,.05,.1,.25]:
  h=set_precision(g,step).buffer(step,join_style=2).buffer(-step,join_style=2).simplify(step,True)
  delta=h.symmetric_difference(g).area
  opts.append({'grid':step,'difference':delta,'polys':[{'outer':list(a.exterior.coords),'holes':[list(i.coords) for i in a.interiors]} for a in ([h] if h.geom_type=='Polygon' else h.geoms) if a.area>.001]})
 rows.append(dict(floor=fl,component=idx,z=z,dz=lv['z1']-z,profile=pi,origin=row['origin'],arcs=row['arcs'],options=opts))
(w/'repair-profiles.json').write_text(json.dumps(rows))
