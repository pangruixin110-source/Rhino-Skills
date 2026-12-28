import json,numpy as np,math
from pathlib import Path
W=Path(__file__).resolve().parent;J=json.loads((W/'grand-plan.json').read_text());B=J['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V']);C=json.loads((W/'cad-plans.json').read_text())['floors'];paths=[]
def xy(s,t):return(O+U*s+V*t).tolist()
def z(t):return min(8600,max(5712,8296-(t+4500)*152/300))
def point(s,t,zz=None):return xy(s,t)+[(z(t)if zz is None else zz)+1100]
for r,side,fanidx in [(next(r for r in C['3F']if r['index']==34),'south',51),(next(r for r in C['3F']if r['index']==33),'north',46)]:
 a=np.array(r['points'][0]);yy=a[1];ps=[]
 for t in [-5100,-4500,600,3000]:
  s=(yy-O[1]-V[1]*t)/U[1];ps.append(point(s,t))
 fan=next(r for r in C['3F']if r['index']==fanidx);end=fan['points'][-1];delta=U*50 if side=='south'else -U*50;end=(np.array(end)+delta).tolist();ps.append(end+[5900])
 paths.append({'key':'landscape-3F-outer-'+side,'floor':'3F','upper':'3F','core':'landscape-grand','method':'exact CAD railing centerline; extended along lower flight outer edge','points':ps})
inner=[]
for side,tab in [('south',J['lo']),('north',J['hi'])]:
 ps=[]
 for k,s in enumerate(tab):
  t=-4500+900*k;ps.extend([point(s,t),point(s,min(t+900,1500))])
 # Terminate the small-step inner rail at the stage edge, follow its true exposed front.
 ps=ps[:12];s0=3445.46 if side=='south'else 21842.983;s1=5579.597 if side=='south'else 19708.844
 ps.extend([point(s0,1500,5712),point(s1,8550.038,5712)]);inner.append(ps)
paths.append({'key':'landscape-3F-inner-stage','floor':'3F','upper':'3F','core':'landscape-grand','method':'CAD step cap lines and exposed stage edge','points':inner[0]+list(reversed(inner[1]))})
(W/'rail-plan.json').write_text(json.dumps({'paths':paths},ensure_ascii=False,indent=2));print('grand rails',len(paths))
