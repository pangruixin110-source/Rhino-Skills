import json
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
from pathlib import Path
r=Path('artifacts/south-rev4-20261105');old=Path('artifacts/south-newcad-20261105');zone=box(80000,87500,101200,104000)
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return[g]
 return [p for q in getattr(g,'geoms',[]) for p in polys(q)]
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]}
rows=json.load(open(r/'slab-current-rings.json'));out={'zone':ser(zone),'floors':{}}
for n,f in enumerate(['1F','2F','3F','4F','5F','6F','RF']):
 p=json.load(open(old/(f+'-plan.json')));z=3600*n;h=3600
 floor={'old_z':p['z'],'z':z,'height':h,'walls':[],'sliding':[]}
 if f!='RF':
  src=json.load(open(old/(f+'-source.json')))
  for i,g in enumerate(src['door_groups']):
   if any('arc' in c for c in g['curves']):continue
   loops=[Polygon(c['points']) for c in g['curves'] if c['closed']]
   if len(loops)!=2:continue
   q=unary_union(loops)
   if not zone.covers(q):continue
   a,b,c,d=q.bounds;w=max(c-a,d-b);t=min(c-a,d-b)
   if not(600<w<3000 and 20<t<200):continue
   base=[[a,(b+d)/2],[c,(b+d)/2]] if c-a>d-b else [[(a+c)/2,b],[(a+c)/2,d]]
   floor['sliding'].append({'baseline':base,'leaves':[ser(l) for l in loops],'source':g['source'],'group':i})
  cutters=unary_union([LineString(x['baseline']).buffer(300,cap_style='flat') for x in floor['sliding']])
  for comp in p['components']:
   levels=[]
   for i,lev in enumerate(comp['levels']):
    geo=unary_union([Polygon(q['outer'],q['holes']) for q in lev['polygons']]).intersection(zone)
    if i<2:geo=geo.difference(cutters)
    levels.append({'z0':[0,900,2200,2650][i],'z1':[900,2200,2650,3300][i],'polygons':[ser(q) for q in polys(geo) if q.area>.1]})
   if any(l['polygons'] for l in levels):floor['walls'].append({'levels':levels})
 # unify existing coplanar slabs FIRST, then split at dorm perimeter and independently shift
 sl=[]
 for row in rows:
  if row['f']!=f:continue
  ou=[x for x in row['rings'] if x['outer']];holes=[x['points'] for x in row['rings'] if not x['outer']]
  sl.extend(Polygon(x['points'],holes) for x in ou)
 g=unary_union(sl);floor['slab_dorm']=[ser(q) for q in polys(g.intersection(zone))];floor['slab_rest']=[ser(q) for q in polys(g.difference(zone))]
 out['floors'][f]=floor
json.dump(out,open(r/'update-plan.json','w'),indent=2)
print({f:{'z':d['z'],'walls':len(d['walls']),'sliding':len(d['sliding']),'slab_dorm':len(d['slab_dorm']),'slab_rest':len(d['slab_rest'])} for f,d in out['floors'].items()})
