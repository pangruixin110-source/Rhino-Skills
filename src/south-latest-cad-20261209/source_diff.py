from pathlib import Path
import json
from shapely.geometry import LineString
from shapely.ops import unary_union
w=Path.cwd()
old=json.loads((w.parent/'south-mcp-production-20261209/vectors.json').read_text())
new=json.loads((w/'vectors.json').read_text())
ff=('建-墙-砖','建-门','建-窗')
results={}
for k in sorted(new):
 if not k.startswith(('wall-','dorm-')):continue
 changed={}
 for l in ff:
  def u(x):return unary_union([LineString(z['xy']) for z in x.get(k,[]) if z['layer']==l and len(z['xy'])>=2])
  a,b=u(old),u(new)
  added=b.difference(a.buffer(1)).length
  removed=a.difference(b.buffer(1)).length
  if max(added,removed)>1:changed[l]={'added_mm':round(added,2),'removed_mm':round(removed,2)}
 if changed:results[k]=changed
(w/'source-diff.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print(json.dumps(results,ensure_ascii=False))
