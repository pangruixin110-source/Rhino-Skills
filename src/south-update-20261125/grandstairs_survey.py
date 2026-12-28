from pathlib import Path
import json
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
w=Path(__file__).resolve().parent;j=json.loads((w/'cad-slim.json').read_text());fm=json.loads((w/'frame-map.json').read_text());out={};fig,axs=plt.subplots(1,2,figsize=(13,12))
for fl,ax in zip(['2F','3F'],axs):
 fr=next(r for r in fm if r['floor']==fl);ox,oy=fr['origin'];rows=[]
 for r in j['leaves']:
  if 'points'not in r:continue
  a,b=r['bbox'];aa=[a[0]-ox,a[1]-oy];bb=[b[0]-ox,b[1]-oy]
  if aa[0]>73000 and bb[0]<95000 and aa[1]>49000 and bb[1]<74000:
   ps=[[p[0]-ox,p[1]-oy]for p in r['points']];row={k:v for k,v in r.items()if k not in ['points','segments']};row['points']=ps;rows.append(row);ax.plot([p[0]for p in ps],[p[1]for p in ps],lw=.8);k=len(rows)-1;ax.text(ps[0][0],ps[0][1],str(k),fontsize=6)
 out[fl]=rows;ax.set_title(fl);ax.set_aspect('equal');ax.grid(alpha=.2)
print([(fl,len(rr),[(i,r['layer'],r['closed'],round(r['length'],1),len(r['points']))for i,r in enumerate(rr)])for fl,rr in out.items()]);(w/'grandstairs-lines.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));fig.tight_layout();fig.savefig(w/'grandstairs-plan.png',dpi=170)
