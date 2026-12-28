import json,collections
from pathlib import Path
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
w=Path(__file__).resolve().parent;j=json.loads((w/'survey.json').read_text());ox=2258476.371016913;oy=-2524377.882485246;fig,ax=plt.subplots(figsize=(15,12));colors={'建-墙-砖':'black','建-门':'tab:blue','建-楼梯':'tab:green','建-窗':'red','建-三维-栏杆':'gray'}
for r in j['leaves']:
 if r['layer']not in colors or'points'not in r:continue
 p=[(x-ox,y-oy)for x,y,z in r['points']];ax.plot(*zip(*p),color=colors[r['layer']],lw=.6)
for r in j['instances']:
 if r['layer']!='建-门':continue
 # only terminal instance labels with own transformed leaf bbox
 rr=[a for a in j['leaves']if r['name']in a['names']and r['id']==a['parent']]
 if not rr:continue
 x=(min(a['bbox'][0][0]for a in rr)+max(a['bbox'][1][0]for a in rr))/2-ox;y=(min(a['bbox'][0][1]for a in rr)+max(a['bbox'][1][1]for a in rr))/2-oy;ax.text(x,y,r['name'],fontsize=7,color='purple')
ax.set_aspect('equal');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(w/'cad-plan.png',dpi=160)
print('saved')
