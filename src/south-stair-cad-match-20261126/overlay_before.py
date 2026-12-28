from pathlib import Path
import json,numpy as np
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'cad-3F-regions.json').read_text());B=J['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V'])
def uv(p):return[float(np.dot(np.array(p[:2])-O,U)),float(np.dot(np.array(p[:2])-O,V))]
expected=unary_union([Polygon(r['outer'],r['holes'])for r in J['regions']]);cad=unary_union([LineString([uv(p)for p in r['points']])for r in json.loads((W/'cad-plans.json').read_text())['floors']['3F']if r['layer']=='建-墙-砖']);ps=[];edges=[]
for r in json.loads((W/'old-actual-3F-faces.json').read_text()):
 outer=next(l['points']for l in r['loops']if l['type']=='Outer');holes=[l['points']for l in r['loops']if l['type']=='Inner'];p=Polygon([uv(q)for q in outer],[[uv(q)for q in h]for h in holes]);ps.append(p);edges.append(p.boundary)
old=unary_union(ps);e=unary_union(edges);report={'footprint_extra_mm2':old.difference(expected).area,'footprint_missing_mm2':expected.difference(old).area,'cad_edges_missing_length_mm':cad.difference(e.buffer(.01)).length,'extra_horizontal_edges_mm':e.difference(cad.buffer(.01)).length};(W/'before-cad-comparison.json').write_text(json.dumps(report,indent=2));print(report)
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(16,9))
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for x in getattr(g,'geoms',[])for q in lines(x)]
for l in lines(e):ax.plot(*l.xy,c='tomato',lw=1.8)
for l in lines(cad):ax.plot(*l.xy,c='black',lw=.7)
ax.set_aspect('equal');ax.set_title('Before: CAD black / actual model red');fig.savefig(W/'before-top-overlay.png',dpi=140)
