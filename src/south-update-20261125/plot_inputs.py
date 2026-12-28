from pathlib import Path
import json,collections
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
w=Path(__file__).resolve().parent;j=json.loads((w/'cad-slim.json').read_text());fm=json.loads((w/'frame-map.json').read_text());fig,axs=plt.subplots(1,2,figsize=(18,9))
for fl,ax in zip(['2F','3F'],axs):
 fr=next(r for r in fm if r['floor']==fl);a,b=fr['bbox'];origin=fr['origin'];rr=[r for r in j['leaves']if a[0]<=(r['bbox'][0][0]+r['bbox'][1][0])/2<=b[0]and a[1]<=(r['bbox'][0][1]+r['bbox'][1][1])/2<=b[1]]
 for r in rr:
  if'points'not in r:continue
  ps=r['points'];color={'建-墙-砖':'#555555','建-窗':'#168bb0','建-门':'#e78a31','_0':'#a225b8','看线':'#228833','建-尺寸':'#ff0000'}.get(r['layer'],'#cccccc');ax.plot([p[0]-origin[0]for p in ps],[p[1]-origin[1]for p in ps],color=color,lw=.5)
 ax.set_aspect('equal');ax.set_title(fl);ax.set_xlim(0,168200);ax.set_ylim(0,118800);ax.grid(alpha=.2)
 print(fl,'texts',[(r.get('text'),[round(v-origin[i])for i,v in enumerate(r.get('position',[0,0])[:2])])for r in rr if'text'in r]);print(fl,'zero',[(r['names'],r['bbox'])for r in rr if r['layer']=='_0'])
fig.tight_layout();fig.savefig(w/'new-2F-3F-plan.png',dpi=150)
