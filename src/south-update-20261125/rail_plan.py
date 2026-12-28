import json,math
from pathlib import Path
import numpy as np
W=Path(__file__).parent;J=json.load(open(W/'grand-plan.json'));B=J['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V']);S=json.load(open(W/'grandstairs-lines.json'))['3F'];paths=[]
def xy(s,t):return(O+U*s+V*t).tolist()
def nose(t):return max(4800,min(8600,8600-(t+4200)*152/300))
def railpoint(p,z):return[p[0],p[1],z+1100]
for side,Y,fan in [('south',B['y0'],65),('north',B['y1'],66)]:
 points=[]
 for t in [-4500,-4200,2700,3000]:
  ss=(Y-O[1]-V[1]*t)/U[1];points.append(railpoint(xy(ss,t),nose(t)))
 p=S[fan]['points'];start,end=p;points.append(railpoint(start,4800));points.append(railpoint(end,4800))
 paths.append({'key':'2F|3F|grand-playground-outer-'+side,'floor':'2F','upper':'3F','core':'grand-playground','method':'exact CAD outer walking and fan edge; nosing elevation','points':points})
inners=[]
for side,tab,fan in [('south',B['lo'],85),('north',B['hi'],87)]:
 pp=[]
 for t in range(-4500,1501,300):pp.append(railpoint(xy(tab[str(t)],t),nose(t)))
 pp.append(railpoint(S[fan]['points'][-1],5712));inners.append(pp)
# Continuous inner walking rails turn along the real exposed stage front; no rail crosses either entry.
paths.append({'key':'2F|3F|grand-playground-inner-stage','floor':'2F','upper':'3F','core':'grand-playground','method':'exact CAD inner walking edges and exposed stage front','points':inners[0]+list(reversed(inners[1]))})
(W/'rail-plan.json').write_text(json.dumps({'paths':paths,'profile':'original 80x40','height':1100,'stage_z':5712},ensure_ascii=False,indent=2));print('paths',len(paths),'points',sum(len(p['points'])for p in paths))
