import json,collections
from pathlib import Path
from shapely.geometry import LineString
from shapely.ops import unary_union
w=Path.cwd()
v=json.loads((w/'vectors.json').read_text())
cad={}
for key,rows in v.items():
 if key.startswith(('stairs-','landscape-')):
  role='建-楼梯' if key.startswith('stairs-') else '0-景观台阶'
  cad[key]=unary_union([LineString(r['xy']) for r in rows if r['layer']==role and len(r['xy'])>=2]).buffer(12)
rows=json.loads((w/'stair-edges.json').read_text());groups=collections.defaultdict(list)
for s in rows:
 family='stairs' if s['layer']=='AI建模::建-楼梯' and s['local']!='True' else 'landscape'
 s['family']=family
 un=unary_union([LineString(r['xy']) for r in s['lines'] if len(r['xy'])>=2])
 checks={}
 for fl in dict.fromkeys((s['source_floor'],s['floor'],s['upper'])):
  for candidate in ('stairs','landscape'):
   q=cad.get(f'{candidate}-{fl}')
   if q is not None and un.length>0:checks[f'{candidate}-{fl}']=un.intersection(q).length/un.length
 s['coverage']=checks
 s['best']=max(checks.values(),default=0)
 s['source_frame']=max(checks,key=checks.get) if checks else None
 groups[(family,s['floor'],s['core'])].append(s)
matched=[];unmatched=[];review=[]
for key, ss in groups.items():
 vals=[s['best'] for s in ss]
 core_good=key[2] and max(vals)>=.8 and sum(vals)/len(vals)>=.53
 for s in ss:
  entry={k:v for k,v in s.items() if k!='lines'}
  if s['best']>=.72 or (core_good and s['best']>=.33):matched.append(entry)
  else:unmatched.append(entry)
 review.append((key,[round(x,2) for x in vals]))
print('matched',collections.Counter(s['family'] for s in matched),'unmatched',collections.Counter(s['family'] for s in unmatched))
print('unmatched groups',[(k,p) for k,p in review if min(p)<.72][:100])
(w/'stair-match.json').write_text(json.dumps(dict(matched=matched,unmatched=unmatched),ensure_ascii=False,indent=2))
