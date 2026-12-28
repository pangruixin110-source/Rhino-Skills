import json
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path('artifacts/south-repair-20261105');old=Path('artifacts/south-multifloor-20261105');fig,axes=plt.subplots(2,2,figsize=(20,17))
for f,row in [('2F',0),('5F',1)]:
 items=json.load(open(r/(f+'-all-source.json')));p=json.load(open(old/(f+'-plan.json')))
 for ax in axes[row]:
  for c in items:
   col={'建-墙-砖':'black','建-墙-填充':'purple','建-三维-栏杆':'green','建-窗':'cyan','建-门':'orange'}.get(c['layer'],'#bbbbbb');ps=c['points'];ax.plot(*zip(*ps),color=col,lw=.5 if col!='#bbbbbb' else .15)
  for poly in p['slabs']:
   ax.plot(*zip(*poly['outer']),color='blue',lw=1)
   for h in poly['holes']:ax.plot(*zip(*h),color='blue',lw=.7)
  ax.set_aspect('equal')
 axes[row,0].set_xlim(10000,150000);axes[row,0].set_ylim(15000,115000);axes[row,0].set_title(f+' source and existing slab')
 axes[row,1].set_xlim(74000,105000);axes[row,1].set_ylim(83000,108000);axes[row,1].set_title(f+' upper central building')
fig.savefig(r/'diagnostic-plans.png',dpi=140)
