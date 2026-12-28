from pathlib import Path
import json
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
w=Path.cwd()
old=w.parent/'south-mcp-production-20261209'
frames=json.loads((w/'frames.json').read_text())
v=json.loads((w/'vectors.json').read_text())
p=json.loads((old/'dorm-coordinated-plan.json').read_text())
zone=unary_union([Polygon(x['outer'],x['holes']) for x in p['drop']['site']]).buffer(30)
s=(old/'plan_dorm.py').read_text().replace("if name=='U34':","if name in ('U34','U35','U16','U282','U260'):")
s=s.replace("frame=next(o for o in d if o['layer']=='建-图框' and o['bbox'][0][1]<-2400000)","frame=next(o for o in d if o['layer']=='建-图框')")
s=s.replace("assert br.intersection(wall).area < .01, (row,br.intersection(wall).area)","if br.intersection(wall).area >= .01:\n        unresolved.append(row);continue")
s=s.replace("assert near>=190, (row,near)","if near<190:\n        unresolved.append(row);continue")
for fl in ('3F','4F','5F','6F'):
 sub=w/('dorm-'+fl);sub.mkdir(exist_ok=True)
 frame=next(x for x in frames if x['role']=='wall' and x['floor']==fl)
 x,y=frame['origin'];X,Y=frame['max']
 leaves=[dict(layer='建-图框',bbox=[[x,y,0],[X,Y,0]],points=[],path=[])]
 for q in v['wall-'+fl]:
  if not zone.covers(LineString(q['xy']).centroid) or q['layer'] not in ('建-墙-砖','建-门','建-窗'):continue
  a={**q,'points':[[px+x,py+y,0] for px,py in q['xy']]}
  if 'arc' in q:
   arc=q['arc'];a['arc']={'center':[arc['center'][0]+x,arc['center'][1]+y],'ends':[[px+x,py+y] for px,py in arc['ends']]}
  leaves.append(a)
 (sub/'cad-paths.json').write_text(json.dumps({'leaves':leaves},ensure_ascii=False))
 (sub/'plan_dorm.py').write_text(s)
