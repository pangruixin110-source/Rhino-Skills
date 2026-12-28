import json,numpy as np,collections
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
W=Path(__file__).parent;P=json.load(open(W/'new-plan.json'));out=[]
def lines(g):
 if g.is_empty:return[]
 if g.geom_type=='LineString':return[g]
 return[p for x in getattr(g,'geoms',[])for p in lines(x)]
for fl,p in P.items():
 wall=unary_union([Polygon(q['outer'],q['holes'])for q in p['wall_material']])
 for i,ps in enumerate(p['doors']):
  a,b=map(np.array,ps);u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]]);cand=[]
  for pp in [a-u*30,b+u*30]:
   section=LineString([pp-n*1500,pp+n*1500]).intersection(wall);bands=[]
   for l in lines(section):
    v=sorted(np.dot(np.array(q)-pp,n)for q in l.coords);lo,hi=v[0],v[-1];dist=max(lo,0,-hi)
    if hi-lo>49 and dist<151:bands.append((dist,hi-lo,lo,hi))
   if bands:cand.append(min(bands))
  if len(cand)==2:
   low=min(c[2]for c in cand);high=max(c[3]for c in cand);confidence=abs(cand[0][2]-cand[1][2])<5 and abs(cand[0][3]-cand[1][3])<5
  elif cand:low,high=cand[0][2:];confidence=False
  else:low,high=-100,100;confidence=False
  out.append({'floor':fl,'index':i,'range':[low,high],'width':high-low,'consistent_jambs':bool(confidence),'candidates':cand})
(W/'door-depth-report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(collections.Counter((r['floor'],r['consistent_jambs'])for r in out));print('cross',collections.Counter(round(r['width'])for r in out));print('offset',collections.Counter((round(r['range'][0]),round(r['range'][1]))for r in out));print('bad',[(r['floor'],r['index'],r['candidates'])for r in out if not r['consistent_jambs']][:15])
