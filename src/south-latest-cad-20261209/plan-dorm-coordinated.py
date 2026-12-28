from pathlib import Path
import json,importlib.util,collections
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import set_precision
w=Path.cwd();old=w.parent/'south-mcp-production-20261209'
a=json.loads((old/'dorm-coordinated-plan.json').read_text())
def geo(rows):
 return set_precision(unary_union([Polygon(q['outer'],q['holes']) for q in rows]),.001)
def polys(g):
 return [g] if g.geom_type=='Polygon' and not g.is_empty else [p for h in getattr(g,'geoms',[]) for p in polys(h)]
def ser(g):
 return [{'outer':list(p.exterior.coords),'holes':[list(x.coords) for x in p.interiors]} for p in polys(g) if p.area>.01]
spec=importlib.util.spec_from_file_location('stages',Path.home()/'.codex/skills/rhino-planar-solids/scripts/plan_stages.py')
st=importlib.util.module_from_spec(spec);spec.loader.exec_module(st)
def world(rows,origin):
 x,y=origin
 return geo([dict(outer=[[u+x,v+y] for u,v in r['outer']],holes=[[[u+x,v+y] for u,v in h] for h in r['holes']]) for r in rows])
dn=a['drop'];drop=geo(dn['drop']);roof=geo(a['roof'])
result={};levels=list(dn['levels'])
for i,fl in enumerate(levels):
 p=json.loads((w/('dorm-'+fl)/'dorm-plan.json').read_text())
 doors=[];seen=[]
 for d in p['doors']:
  g=geo(d['poly'])
  if any(g.intersection(q).area/min(g.area,q.area)>.8 for q in seen):continue
  doors.append(d);seen.append(g)
 wins=[];seen=[]
 for t in p['windows']:
  g=geo(t['poly'])
  if any(g.intersection(q).area/min(g.area,q.area)>.8 for q in seen):continue
  wins.append(t);seen.append(g)
 door=geo([u for t in doors for u in t['poly']]); win=geo([u for t in wins for u in t['poly']])
 full=unary_union([geo(p['wall']),door,win])
 if i+1<len(levels):
  upper=dn['levels'][levels[i+1]]
  low=full.intersection(world(upper['stage']['levels'][0]['polygons'],upper['origin']))
  high=full.intersection(world(upper['stage']['levels'][-1]['polygons'],upper['origin'])).difference(low)
 else:
  low=Polygon();high=full.intersection(roof)
 bands=[(-200,0,full.intersection(drop)),(0,1200,full.difference(door)),(1200,2200,full.difference(door.union(win))),
        (2200,2400,full.difference(win)),(2400,3250,full),(3250,3300,full.difference(low)),(3300,3450,high)]
 s=st.plan_stages([dict(z0=lo,z1=hi,polygons=ser(g)) for lo,hi,g in bands])
 x,y=full.bounds[:2]
 for lv in s['levels']+s['caps']:
  for p2 in lv['polygons']:
   p2['outer']=[[u-x,v-y] for u,v in p2['outer']]
   p2['holes']=[[[u-x,v-y] for u,v in h] for h in p2['holes']]
 result[fl]=dict(z=dn['levels'][fl]['z'],origin=[x,y],stage=s,doors=doors,windows=wins,unresolved=p['doors_unresolved'])
(w/'dorm-coordinated-plan.json').write_text(json.dumps(result,ensure_ascii=False))
print({k:(len(v['doors']),len(v['windows']),len(v['unresolved'])) for k,v in result.items()})
