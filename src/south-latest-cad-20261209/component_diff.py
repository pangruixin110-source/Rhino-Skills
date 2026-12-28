from pathlib import Path
import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
w=Path.cwd()
old=json.loads((w.parent/'south-three-layers-20261209/solid-plan.json').read_text())
new=json.loads((w/'solid-plan.json').read_text())
def levels(row):
 x,y,z=row['origin']
 return {(lv['z0']+z,lv['z1']+z):unary_union([
   Polygon([(a+x,b+y) for a,b in p['outer']], [[(a+x,b+y) for a,b in h] for h in p['holes']])
   for p in lv['polygons']]) for lv in row['component']['levels']}
q={}
for fl,cur in new.items():
 before=old[fl]['components']
 positions={r['index']:r for r in before}
 prior={k:levels(r) for k,r in positions.items()}
 same={};changed=[]
 for r in cur['components']:
  i=r['index']; hh=levels(r)
  o=r['origin']
  candidates=[k for k,a in positions.items() if k not in same.values() and all(abs(q-p)<=.002 for q,p in zip(o,a['origin']))]
  v=next((k for k in candidates if hh.keys()==prior[k].keys() and all(g.symmetric_difference(prior[k][h]).area<.25 for h,g in hh.items())),None)
  if v is None:changed.append(i)
  else:same[i]=v
 q[fl]=dict(old_keep=list(same.values()),new_keep=list(same.keys()),new_build=changed,old_remove=[i for i in positions if i not in same.values()])
(w/'component-diff.json').write_text(json.dumps(q,indent=2))
print({k:(len(v['old_keep']),len(v['new_build'])) for k,v in q.items()})
