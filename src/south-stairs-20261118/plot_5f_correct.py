import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
r=Path(__file__).resolve().parent;cs=[x for x in json.loads((r/'stair-clusters-draft.json').read_text()) if x['floor']=='5F'];fig,axs=plt.subplots(4,6,figsize=(24,18))
for c,ax in zip(cs,axs.flat):
 for i,p in enumerate(c['points']):
  ax.plot([q[0] for q in p],[q[1] for q in p],lw=.8);ax.text(p[0][0],p[0][1],str(i),fontsize=5)
 ax.set_aspect('equal');ax.set_title('5F-'+str(c['cluster']));ax.tick_params(labelsize=5)
fig.tight_layout();fig.savefig(r/'5F-correct-details.png',dpi=150)
