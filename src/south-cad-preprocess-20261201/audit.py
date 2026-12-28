import json,math,collections
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).parent
paths=['artifacts/south-update-20261125/new-plan.json','artifacts/south-lower-teaching-walls-20261126/new-plan.json']
jobs=[json.load(open(p))['1F']for p in paths]
def shape(p):return Polygon(p['outer'],p['holes'])
gs={r:unary_union([shape(p)for j in jobs for p in j[k]])for r,k in [('wall','wall_material'),('window','window_regions'),('door','door_opening_regions')]}
for k,g in gs.items():
 ps=list(g.geoms)if g.geom_type=='MultiPolygon'else[g];edges=[];ob=[]
 for p in ps:
  for ring in [p.exterior,*p.interiors]:
   for a,b in zip(ring.coords,list(ring.coords)[1:]):
    l=math.dist(a,b);ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90;err=min(ang,90-ang);edges.append((l,abs(l-round(l))))
    if err>.01:ob.append([a,b,l,err])
 print(k,'polys',len(ps),'valid',g.is_valid,'area',g.area,'edges',len(edges),'nonint .01',sum(e>.01 for l,e in edges),'nonint .1',sum(e>.1 for l,e in edges),'oblique',len(ob),'ob examples',ob[:4])
for a,b in [('wall','door'),('wall','window'),('door','window')]:print(a,b,'overlap',gs[a].intersection(gs[b]).area)
u=unary_union(list(gs.values()));print('union components',len(u.geoms),'areas',sorted([p.area for p in u.geoms]))
