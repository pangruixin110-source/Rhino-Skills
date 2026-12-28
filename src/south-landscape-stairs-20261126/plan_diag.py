import json,numpy as np
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).resolve().parent;A=json.loads((W/'cad.json').read_text());frames=sorted([x for x in A if x['layer']=='建-图框'],key=lambda x:-x['bbox'][0][1]);O={str(i+1)+'F':x['bbox'][0][:2]for i,x in enumerate(frames)}
rows={}
for fl,o in O.items():
 rows[fl]=[]
 for i,r in enumerate(A):
  if 'points'not in r or r['layer']=='建-图框':continue
  mid=np.mean(r['points'],axis=0)
  if o[0]<=mid[0]<=o[0]+168200 and o[1]<=mid[1]<=o[1]+118800:
   rr=dict(r);rr['index']=i;rr['points']=[[p[0]-o[0],p[1]-o[1]]for p in r['points']];rows[fl].append(rr)
 fig,ax=plt.subplots(figsize=(14,11))
 for r in rows[fl]:
  ps=np.array(r['points']);c='red'if r['layer']=='建-三维-栏杆'else 'black'if r['layer']=='建-墙-砖'else'gray';ax.plot(ps[:,0],ps[:,1],c=c,lw=.8);m=ps.mean(axis=0);ax.text(*m,str(r['index']),fontsize=7,color=c)
 ax.set_aspect('equal');ax.set_title(fl);fig.savefig(W/(fl+'-plan.png'),dpi=140)
(W/'cad-plans.json').write_text(json.dumps({'origins':O,'floors':rows},ensure_ascii=False,indent=2));print({k:len(v)for k,v in rows.items()})
