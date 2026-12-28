import json
from pathlib import Path
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
W=Path(__file__).parent;p=json.loads((W/'final-plan.json').read_text());samples=[]
for f,fp in p.items():
 for z in fp['zones']:
  for ci,c in enumerate(z['walls']):
   for lev in c['levels']:
    for poly in lev['polygons']:
     q=Polygon(poly['outer'],poly['holes']);pt=q.representative_point();samples.append({'floor':f,'zone':z['zone'],'kind':'wall_material','point':[pt.x,pt.y,z['z']+(lev['z0']+lev['z1'])/2],'inside':True})
  for role,rows in [('door',z['doors']),('sliding', [s['axis'] for s in z['sliding']])]:
   for ps in rows:
    pt=LineString(ps).interpolate(.5,normalized=True);samples.append({'floor':f,'zone':z['zone'],'kind':role+'_opening','point':[pt.x,pt.y,z['z']+1100],'inside':False})
  for win in z['windows']:
   q=Polygon(win['outer'],win['holes']);pt=q.representative_point();samples.append({'floor':f,'zone':z['zone'],'kind':'window_opening','point':[pt.x,pt.y,z['z']+z['window_sill']+z['window_height']/2],'inside':False})
  if z['window_sill']==0:
   for win in z['windows']:
    pt=Polygon(win['outer'],win['holes']).representative_point();samples.append({'floor':f,'zone':z['zone'],'kind':'ground_window_low_opening','point':[pt.x,pt.y,z['z']+150],'inside':False})
  for poly in z['slabs']:
   for hole in poly['holes']:
    pt=Polygon(hole).representative_point();samples.append({'floor':f,'zone':z['zone'],'kind':'slab_hole','point':[pt.x,pt.y,z['z']-50],'inside':False})
(W/'qa-samples.json').write_text(json.dumps(samples));print('samples',len(samples))
