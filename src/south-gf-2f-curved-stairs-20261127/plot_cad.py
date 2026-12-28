import json,numpy as np
from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
w=Path(__file__).resolve().parent;j=json.loads((w/'cad-survey.json').read_text());A=j['leaves'];frames=[r for r in A if r['layer']=='建-图框'and r.get('closed')];out=[]
for fidx,f in enumerate(sorted(frames,key=lambda q:q['bbox'][0][0])):
 lo=np.array(f['bbox'][0][:2]);hi=np.array(f['bbox'][1][:2]);rs=[];fig,ax=plt.subplots(figsize=(15,11))
 for i,r in enumerate(A):
  b=np.array(r['bbox']);mid=(b[0,:2]+b[1,:2])/2
  if not np.all(mid>=lo)or not np.all(mid<=hi)or r['layer']=='建-图框':continue
  r=dict(r,index=i)
  if 'points'in r:
   p=np.array(r['points'])[:,:2]-lo;r['points']=p.tolist();c='red'if r['layer']=='建-三维-栏杆'else'green'if r['layer']=='0-楼板线'else'black';ax.plot(*p.T,c=c,lw=.7);m=p.mean(axis=0);ax.text(*m,str(i),fontsize=7,color=c)
  if 'text'in r:
   p=np.array(r['position'][:2])-lo;r['position']=p.tolist();ax.text(*p,r['text'],fontsize=11,color='blue')
  rs.append(r)
 ax.set_aspect('equal');ax.set_title('Frame '+str(fidx));fig.savefig(w/('cad-frame-'+str(fidx)+'.png'),dpi=130);out.append({'frame':fidx,'origin':lo.tolist(),'bbox':f['bbox'],'objects':rs})
(w/'cad-plans.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print([{k:v for k,v in x.items()if k!='objects'}|{'count':len(x['objects']),'texts':[r['text']for r in x['objects']if 'text'in r]}for x in out])
