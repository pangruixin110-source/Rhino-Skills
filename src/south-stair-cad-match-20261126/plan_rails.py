import json,numpy as np
from pathlib import Path
W=Path(__file__).resolve().parent;old=W.parent/'south-landscape-stairs-20261126';j=json.loads((old/'rail-plan-final.json').read_text());b=json.loads((W/'cad-3F-regions.json').read_text())['basis'];O=np.array(b['O']);U=np.array(b['U']);V=np.array(b['V']);C={q['index']:q for q in json.loads((W/'cad-plans.json').read_text())['floors']['3F']}
def uv(p):d=np.array(p[:2])-O;return np.array([d@U,d@V])
def xy(p):return list(O+U*p[0]+V*p[1])
def top(t):return 9700-(min(0,max(-4500,t))+4500)*2850/4500 if t<0 else 6850
for n,ci,edge,side in [(0,34,51,1),(1,33,46,-1)]:
 p,q=C[ci]['points'];pu,qu=uv(p),uv(q);zturn=1800;turn=pu+(qu-pu)*(zturn-pu[1])/(qu[1]-pu[1]);at0=pu+(qu-pu)*(0-pu[1])/(qu[1]-pu[1]);edgeEnd=uv(C[edge]['points'][-1]);edgeEnd[0]+=side*50
 j['paths'][n]['points']=[[*p,9700],[*xy(at0),6850],[*xy(turn),6850],[*q,5900],[*xy(edgeEnd),5900]];j['paths'][n]['method']='exact CAD centerline; stage pause; exact L flight outer edge endpoint 50mm inward'
sp=[]
for i in [64,63,62,61,60,59,58]:
 for p in reversed(C[i]['points']):sp.append([*p,top(uv(p)[1])])
npth=[]
for i in [52,53,54,55,56,57,41]:
 for p in C[i]['points']:npth.append([*p,top(uv(p)[1])])
bridge=[[*p,6850]for p in [C[47]['points'][0],C[47]['points'][-1],C[42]['points'][-1],C[42]['points'][0]]]
j['paths'][2]['points']=sp+bridge+list(reversed(npth));j['paths'][2]['method']='CAD stair cap segments and exact source stage edge; 5750mm stage'
for i in [3,4]:
 j['paths'][i]['points'][-1][1]=48616.772926
 j['paths'][i]['method']='full 1F CAD upper platform side; 1500mm platform, 1100mm guard'
(W/'rail-plan-final.json').write_text(json.dumps(j,ensure_ascii=False,indent=2))
s=(old/'build_handrails_final.py').read_text().replace(str(old.resolve())+'/',str(W.resolve())+'/').replace("'south-landscape-20261126-mail175'","'south-stair-cad-match-20261126'");(W/'build_handrails_final.py').write_text(s)
s=(old/'bake_gh_final.py').read_text().replace(str(old.resolve())+'/',str(W.resolve())+'/').replace("'south-landscape-20261126-mail175'","'south-stair-cad-match-20261126'").replace('20261126-景观台阶栏杆-第1次修改.gh','20261126-景观台阶CAD及平台栏杆-第2次修改.gh');(W/'bake_gh_final.py').write_text(s)
