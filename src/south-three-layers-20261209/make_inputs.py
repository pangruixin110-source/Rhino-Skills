from pathlib import Path
import json,collections
w=Path.cwd();archive=w.parent/'south-cad-20261208/wall-candidate'; current=w.parent/'south-mcp-production-20261209'
v=json.loads((current/'vectors.json').read_text())
for key,rows in v.items():
 if not key.startswith('wall-'):continue
 fl=key.split('-')[1]
 if fl=='RF':continue
 prior=json.loads((archive/(fl+'-source.json')).read_text())
 items=[];windows=collections.defaultdict(list);doors=collections.defaultdict(list)
 for x in rows:
  layer=x['layer']
  a=dict(points=x['xy'],closed=x['closed'],linear=x['type']=='LineCurve' or x['type']=='PolylineCurve' and len(x['xy'])==2,source=x['id'])
  if 'arc' in x:a['arc']=x['arc']
  if layer=='建-墙-砖':items.append(dict(role='wall',**a))
  elif layer=='建-窗':
   if x['path']:windows[tuple(x['path'])].append(a)
   else:items.append(dict(role='window_raw',**a))
  elif layer=='建-门':
   if x['path']:doors[x['path'][0]].append(a)
   else:items.append(dict(role='door_raw',**a))
 items.extend(dict(role='window',source='/'.join(k),curves=curves) for k,curves in windows.items())
 prior['items']=items
 prior['door_groups']=[dict(source=k,curves=cs) for k,cs in doors.items()]
 (w/(fl+'-source.json')).write_text(json.dumps(prior,ensure_ascii=False))
