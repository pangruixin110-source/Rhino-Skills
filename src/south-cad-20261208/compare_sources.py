import json
from pathlib import Path
from shapely.geometry import LineString
from shapely.ops import unary_union
W=Path.cwd(); V=json.loads(Path('vectors.json').read_text())
def union(a):
 return unary_union([LineString(x) for x in a if len(x)>1])
def compare(new,old):
 a,b=union(new),union(old)
 if not a.length or not b.length:return None
 return [round(100*(1-a.difference(b.buffer(0.5)).length/a.length),2),round(100*(1-b.difference(a.buffer(0.5)).length/b.length),2)]
data={}
for k,v in V.items():
 if not k.startswith('wall-'):continue
 floor=k.split('-')[1]
 prior=json.loads((W.parent/f'south-update-20261125/{floor}-source.json').read_text())['items']
 data[k]=compare([q['xy'] for q in v if q['layer']=='建-墙-砖'],[q['points'] for q in prior if q['role']=='wall'])
old=json.loads((W.parent/'south-sports-dorm-20261202/cad-survey.json').read_text())['leaves']
frames=json.loads(Path('frames.json').read_text())
for q in frames:
 role=q['role'];k=role+'-'+q['floor']
 if role not in ('sports','dorm'):continue
 ox,oy=q['origin'];u,v=q['max']
 layers=['Z-SITE-SPRT(体育活动场地)'] if role=='sports' else ['建-墙-砖','FF-FURN','建-门','建-窗','建-三维-栏杆']
 data[k]={}
 for l in layers:
  p=[[[x-ox,y-oy] for x,y,z in o['points']] for o in old if o.get('points') and o['layer']==l and ox<=(o['bbox'][0][0]+o['bbox'][1][0])/2<u and oy<=(o['bbox'][0][1]+o['bbox'][1][1])/2<v]
  data[k][l]=compare([o['xy'] for o in V[k] if o['layer']==l],p)
Path('source-diff.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
print(json.dumps(data,ensure_ascii=False))
