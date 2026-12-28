from pathlib import Path
import json,random
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;P=json.load(open(W/'plan.json'));C=json.load(open(W.parent/'south-fourth-correction-20261117/final-plan.json'));probes=[];wind=[]
def reg(lv):return unary_union([Polygon(p['outer'],p.get('holes',[]))for p in lv['polygons']])
for row in P['components']:
 fl=row['floor'];zone=next(z for z in C[fl]['zones']if z['zone']=='Teaching');c=zone['walls'][row['index']];hh=P['heights'][fl];base=P['floor_z'][fl];oldhead=zone['height']-950;oldtop=zone['height']-300
 def oz(z):
  if abs(z-oldhead)<.01:return hh-950
  if abs(z-oldtop)<.01:return hh-300
  return z
 old=[(oz(lv['z0']),oz(lv['z1']),reg(lv))for lv in c['levels']];new=[]
 ox,oy,_=row['origin']
 for lv in row['component']['levels']:
  g=reg(lv);from shapely.affinity import translate;new.append((lv['z0'],lv['z1'],translate(g,ox,oy)))
 candidates={}
 for a,b,g in old+new:
  ps=[g]if g.geom_type=='Polygon'else list(g.geoms)
  for poly in ps:
   q=poly.representative_point();candidates[(round(q.x,5),round(q.y,5))]=q
 for w in zone['windows']:
  q=Polygon(w['outer'],w.get('holes',[])).representative_point()
  if any(g.covers(q)for a,b,g in old):candidates[(round(q.x,5),round(q.y,5))]=q
 zs=[100,600,1500,2199,2201,hh-951,hh-890,hh-829,hh-310]
 for q in candidates.values():
  for z in zs:
   if z<=0 or z>=hh-300:continue
   eold=any(a<z<b and g.contains(q)for a,b,g in old);enew=any(a<z<b and g.contains(q)for a,b,g in new)
   probes.append({'floor':fl,'component':row['index'],'old_ids':row['old_ids'],'point':[q.x,q.y,base+z],'expected_old':eold,'expected_new':enew})
for fl in P['heights']:
 zone=next(z for z in C[fl]['zones']if z['zone']=='Teaching');base=P['floor_z'][fl];sill=0 if fl=='1F'else 900;head=P['heights'][fl]-830
 for i,w in enumerate(zone['windows']):
  q=Polygon(w['outer'],w.get('holes',[])).representative_point()
  for z,expected in [(sill+1,False),(head-1,False),(head+1,True)]+([]if fl=='1F'else[(sill-1,True)]):wind.append({'floor':fl,'index':i,'point':[q.x,q.y,base+z],'expected':expected})
(W/'qa-plan.json').write_text(json.dumps({'component_probes':probes,'window_probes':wind},ensure_ascii=False));print({'component_probes':len(probes),'window_probes':len(wind)})
