import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon,box
fig,axs=plt.subplots(2,3,figsize=(17,11))
for f,ax in zip(['1F','2F','3F','4F','5F','6F'],axs.flat):
 p=json.load(open('artifacts/south-newcad-20261105/'+f+'-plan.json'))
 for sl in p['slabs']:
  g=Polygon(sl['outer'],sl['holes']);ax.fill(*g.exterior.xy,color='#bce3ff')
  for h in g.interiors:ax.fill(*h.xy,color='white');ax.plot(*h.xy,color='red')
 for c in p['components']:
  for q in c['levels'][-1]['polygons']:
   g=Polygon(q['outer'],q['holes']);ax.plot(*g.exterior.xy,color='black',lw=.6)
 ax.set_xlim(78000,104000);ax.set_ylim(85000,106000);ax.set_aspect('equal');ax.set_title(f)
fig.savefig('artifacts/south-rev4-20261105/dorm-slabs.png',dpi=150)
s=json.load(open('artifacts/south-newcad-20261105/3F-source.json'))
g=s['door_groups'][6];print(json.dumps(g,indent=2)[:7000])
