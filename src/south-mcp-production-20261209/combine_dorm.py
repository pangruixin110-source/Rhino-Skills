from pathlib import Path
import json,importlib.util
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import set_precision
w=Path.cwd(); old=w.parent/'south-sports-dorm-20261202'
a=json.loads((old/'revision2/dorm-build-plan.json').read_text()); b=json.loads((w/'dorm-plan.json').read_text())
def geo(rows):return set_precision(unary_union([Polygon(q['outer'],q['holes']) for q in rows]),.001)
def polys(g):return [g] if g.geom_type=='Polygon' and not g.is_empty else [p for h in getattr(g,'geoms',[]) for p in polys(h)]
def ser(g):return [{'outer':list(p.exterior.coords),'holes':[list(x.coords) for x in p.interiors]} for p in polys(g) if p.area>.01]
oldw,neww=geo(a['wall']),geo(b['wall'])
audit={'new_wall_area_mm2':neww.difference(oldw).area,'removed_wall_area_mm2':oldw.difference(neww).area,'new_doors':[],'door_conflicts':[]}
doors=a['doors'][:]
for d in b['doors']:
 p=geo(d['poly']);match=max((p.intersection(geo(q['poly'])).area/min(p.area,geo(q['poly']).area) for q in doors),default=0)
 if match>.2:continue
 if p.intersection(neww).area>max(500,p.area*.01):
  audit['door_conflicts'].append(d);continue
 doors.append(d);audit['new_doors'].append(d)
door=geo([p for d in doors for p in d['poly']]);window=geo([p for q in a['windows'] for p in q['poly']])
full=unary_union([neww,door,window]);base=[(0,1200,full.difference(door)),(1200,2200,full.difference(door.union(window))),(2200,2400,full.difference(window)),(2400,3300,full)]
spec=importlib.util.spec_from_file_location('stages',Path.home()/'.codex/skills/rhino-planar-solids/scripts/plan_stages.py');st=importlib.util.module_from_spec(spec);spec.loader.exec_module(st)
dn=json.loads((old/'revision2/drops-plan.json').read_text());drop=geo(dn['drop']);roof=geo(dn['site']).difference(geo(a['stairs_holes']))
def world(rows,origin):
 x,y=origin
 return geo([dict(outer=[[u+x,v+y] for u,v in r['outer']],holes=[[[u+x,v+y] for u,v in h] for h in r['holes']]) for r in rows])
result={}
levels=list(dn['levels'])
for i,fl in enumerate(levels):
 lower=dn['levels'][fl]
 if i+1<len(levels):
  upper=dn['levels'][levels[i+1]]
  low=full.intersection(world(upper['stage']['levels'][0]['polygons'],upper['origin']))
  high=full.intersection(world(upper['stage']['levels'][-1]['polygons'],upper['origin'])).difference(low)
 else:
  low=Polygon()
  high=full.intersection(roof)
 bands=[(-200,0,full.intersection(drop)),*base[:-1],(2400,3250,full),(3250,3300,full.difference(low)),(3300,3450,high)]
 stg=st.plan_stages([dict(z0=lo,z1=hi,polygons=ser(unary_union(g))) for lo,hi,g in bands])
 x,y=full.bounds[:2]
 for lv in stg['levels']+stg['caps']:
  for p in lv['polygons']:
   p['outer']=[[u-x,v-y] for u,v in p['outer']]
   p['holes']=[[[u-x,v-y] for u,v in h] for h in p['holes']]
 result[fl]=dict(z=lower['z'],origin=[x,y],stage=stg)
(w/'dorm-coordinated-plan.json').write_text(json.dumps(dict(walls=result,doors=doors,windows=a['windows'],drop=dn,roof=ser(roof),audit=audit),ensure_ascii=False))
print({k:len(v) if isinstance(v,list) else v for k,v in audit.items()})
