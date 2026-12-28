import json,collections
from pathlib import Path
v=json.loads(Path('vectors.json').read_text())
prior=Path('../south-update-20261125')
for k,rows in v.items():
 if not k.startswith('wall-'):continue
 fl=k.split('-')[1]
 if fl=='RF':continue
 old=json.loads((prior/(fl+'-source.json')).read_text())
 it=[];doors=collections.defaultdict(list);wnd=collections.defaultdict(list)
 for x in rows:
  row=dict(points=x['xy'],closed=x['closed'],linear=x['type']=='LineCurve',source=x['id'])
  if 'arc' in x:row['arc']=x['arc']
  path=x['path'] or [x['id']]
  if x['layer']=='建-墙-砖':it.append(dict(role='wall',**row))
  elif x['layer']=='建-窗':
   if x['path']:wnd[path[0]].append(row)
   else:it.append(dict(role='window_raw',**row))
  elif x['layer'] in ('建-门','A_DOOR(门)'):
   if x['path']:doors[path[0]].append(row)
   else:it.append(dict(role='door_raw',**row))
 it.extend(dict(role='window',source=k,curves=d) for k,d in wnd.items())
 old['items']=it
 old['door_groups']=[dict(source=k,curves=d) for k,d in doors.items()]
 (Path('wall-candidate')/(fl+'-source.json')).write_text(json.dumps(old,ensure_ascii=False))
