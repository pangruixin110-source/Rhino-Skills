import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
r=Path(__file__).resolve().parent;a=json.loads((r/'model-analysis.json').read_text());cs=json.loads((r/'stair-clusters-draft.json').read_text());fig,axs=plt.subplots(1,2,figsize=(16,8))
for ax,(floor,extent) in zip(axs,[('GF',(15000,30000,37000,47000)),('1F',(15000,30000,37000,47000))]):
 for x in a:
  if x['floor']==floor and x['role']=='wall_solid':
   for p in x.get('sections',[]):ax.plot([q[0] for q in p],[q[1] for q in p],color='black',lw=.7)
 for c in cs:
  if c['floor']==floor:
   for p in c['points']:ax.plot([q[0] for q in p],[q[1] for q in p],color='red',lw=.7)
 ax.set_xlim(extent[0],extent[1]);ax.set_ylim(extent[2],extent[3]);ax.set_aspect('equal');ax.set_title(floor)
fig.savefig(r/'alignment-check.png',dpi=120)
