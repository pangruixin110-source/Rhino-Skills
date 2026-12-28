import json
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path('artifacts/south-newcad-20261105');fig,axes=plt.subplots(2,3,figsize=(20,16))
for f,ax in zip(['1F','2F','3F','4F','5F','6F'],axes.flat):
 p=json.load(open(r/(f+'-plan.json')))
 for c in p['components']:
  for po in c['levels'][-1]['polygons']:
   q=Polygon(po['outer'],po['holes']);ax.fill(*q.exterior.xy,color='#777777')
   for h in q.interiors:ax.fill(*h.xy,color='white')
 for q in p['slabs']:
  ax.plot(*zip(*q['outer']),color='blue',lw=.7)
  for h in q['holes']:ax.plot(*zip(*h),color='blue',lw=.7)
 for q in p['windows']:ax.plot(*zip(*q['outer']),color='cyan',lw=.5)
 for q in p['doors']:ax.plot(*zip(*q),color='orange',lw=.8)
 for q in p['railing']:ax.plot(*zip(*q),color='green',lw=.5)
 ax.set_aspect('equal');ax.set_xlim(10000,150000);ax.set_ylim(15000,115000);ax.set_title(f)
fig.savefig(r/'newcad-floor-review.png',dpi=140)
