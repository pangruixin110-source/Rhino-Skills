import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
r=Path(__file__).resolve().parent;a=json.loads((r/'cad-flat.json').read_text());fs=sorted([x for x in a if x['layer']=='建-图框'],key=lambda x:-x['bbox'][1]);fig,axs=plt.subplots(3,3,figsize=(21,16))
for i,(f,ax) in enumerate(zip(fs,axs.flat)):
 b=f['bbox']
 for x in a:
  if 'points' not in x or not(b[0]<=x['bbox'][0]<=b[2] and b[1]<=x['bbox'][1]<=b[3]):continue
  p=x['points'];ax.plot([z[0]-b[0] for z in p],[z[1]-b[1] for z in p],linewidth=.5,color='black')
 ax.set_aspect('equal');ax.set_title(str(i)+' '+['RF','6F','5F','4F','3F','2F','1F','GF','B1'][i]);ax.set_xlim(0,168200);ax.set_ylim(0,118800)
fig.tight_layout();fig.savefig(r/'cad-overview.png',dpi=150)
