import json,math
from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parent;cs=json.loads((r/'stair-clusters-draft.json').read_text());flights=[]
for c in cs:
 segs=[]
 for pts in c['points']:
  a=np.array(pts[0]);b=np.array(pts[-1]);v=b-a;length=np.linalg.norm(v)
  if not 650<=length<=15000:continue
  u=v/length
  if u[0]<-.0001 or(abs(u[0])<.0001 and u[1]<0):u=-u
  n=np.array([-u[1],u[0]]);arr=np.array(pts)
  if max(abs((arr-a)@n))>1:continue
  segs.append({'a':a,'b':b,'u':u,'n':n,'ang':round(math.atan2(u[1],u[0])*180/math.pi,1),'length':length})
 # Parallel tread lines grouped by overlapping width and consecutive spacing.
 groups=[]
 for s in segs:
  g=next((g for g in groups if abs(np.cross(g[0]['u'],s['u']))<.002 and abs(np.dot((s['a']+s['b']-g[0]['a']-g[0]['b'])/2,g[0]['u']))<min(s['length'],g[0]['length'])*.3 and abs(s['length']-g[0]['length'])<max(100,g[0]['length']*.12)),None)
  if g is None:groups.append([s])
  else:g.append(s)
 for group in groups:
  u=group[0]['u'];n=group[0]['n'];lines={}
  for s in group:
   k=round(float(np.dot(s['a'],n)),1);lines[k]=s
  keys=sorted(lines);runs=[];run=[]
  for k in keys:
   if run and k-run[-1]>500:runs.append(run);run=[]
   run.append(k)
  if run:runs.append(run)
  for run in runs:
   if len(run)<3:continue
   gaps=np.diff(run);med=float(np.median(gaps))
   if not 180<=med<=450 or max(abs(gaps-med))>max(5,med*.15):continue
   ls=[lines[k] for k in run];pts=[[[float(v) for v in s['a']],[float(v) for v in s['b']]] for s in ls];flights.append({'floor':c['floor'],'frame_index':c['frame_index'],'cluster':c['cluster'],'lines':pts,'line_count':len(pts),'spacing':med,'u':u.tolist(),'n':n.tolist(),'bbox':c['bbox']})
(r/'flights-draft.json').write_text(json.dumps(flights,ensure_ascii=False,indent=2));print('flights',len(flights));print([(x['floor'],x['cluster'],x['line_count'],round(x['spacing'])) for x in flights])
