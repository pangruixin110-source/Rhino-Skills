import json
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;C=json.loads((W/'cad-plans.json').read_text())['floors']['1F'];by={r['index']:r for r in C};ps=by[0]['points'];xs=sorted(p[0]for p in by[8]['points']);ys=sorted({p[1]for i in range(8,18)for p in by[i]['points']});expected=unary_union([Polygon(ps),Polygon([[xs[0],ys[0]],[xs[1],ys[0]],[xs[1],ys[-1]],[xs[0],ys[-1]]])]);actual=[]
for r in json.loads((W/'1F-actual-faces.json').read_text()):
 a=next(x['points']for x in r['loops']if x['type']=='Outer');hs=[x['points']for x in r['loops']if x['type']=='Inner'];actual.append(Polygon(a,hs))
u=unary_union(actual);edges=unary_union([p.boundary for p in actual]);cad=unary_union([LineString(r['points'])for r in C if r['layer']=='建-墙-砖']);j={'passed':u.hausdorff_distance(expected)<.001 and u.symmetric_difference(expected).area<.1,'footprint_symmetric_difference_mm2':u.symmetric_difference(expected).area,'footprint_hausdorff_mm':u.hausdorff_distance(expected),'cad_tread_line_missing_length_mm':cad.difference(edges.buffer(.001)).length};(W/'1F-cad-comparison.json').write_text(json.dumps(j,indent=2));print(j)
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(7,12))
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for c in getattr(g,'geoms',[])for q in lines(c)]
for l in lines(edges):ax.plot(*l.xy,c='tomato',lw=2)
for l in lines(cad):ax.plot(*l.xy,c='black',lw=.8)
ax.set_aspect('equal');ax.set_title('1F full platform: CAD black / Rhino red');fig.savefig(W/'1F-after-top-overlay.png',dpi=130)
