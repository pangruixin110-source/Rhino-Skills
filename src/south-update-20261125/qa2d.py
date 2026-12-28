import json,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
W=Path(__file__).parent;P=json.load(open(W/'new-plan.json'));R=json.load(open(W/'building-report.json'));errors=[];counts={}
for fl,p in P.items():
 full=unary_union([Polygon(q['outer'],q['holes'])for q in p['full_material']]);windows=unary_union([Polygon(q['outer'],q['holes'])for q in p['window_regions']]);cs={}
 for r in [r for r in R['panels']if r['floor']==fl]:
  a,b=r['points'];l=LineString([a[:2],b[:2]]);cs[r['role']]=cs.get(r['role'],0)+1
  for t in [.05,.5,.95]:
   q=l.interpolate(t,normalized=True)
   if full.distance(q)>.01:errors.append({'id':r['id'],'kind':'plane axis outside wall material','floor':fl,'role':r['role'],'distance':full.distance(q),'t':t})
   if r['role']=='window_plane'and windows.distance(q)>.01:errors.append({'id':r['id'],'kind':'axis outside window opening','distance':windows.distance(q),'t':t})
 counts[fl]=cs
json.dump({'counts':counts,'errors':errors},open(W/'qa2d-report.json','w'),ensure_ascii=False,indent=2);print('errors',len(errors));print(errors[:20])
