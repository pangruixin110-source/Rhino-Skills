import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D=json.loads(Path('vectors.json').read_text())
fig,axes=plt.subplots(2,3,figsize=(17,9))
for ax,k in zip(axes.flat,['sports-GF','sports-2F','dorm-3F','wall-1F','stairs-1F','landscape-2F']):
 v=D[k]
 for l in sorted({r['layer'] for r in v}):
  ax.add_collection(LineCollection([r['xy'] for r in v if r['layer']==l],linewidths=.55,label=l))
 ax.autoscale();ax.set_aspect('equal');ax.set_title(k)
fig.tight_layout();fig.savefig('drawing-roles.png',dpi=110)
