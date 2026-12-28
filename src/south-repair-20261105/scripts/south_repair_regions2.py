import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize,nearest_points
from shapely import set_precision
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
old=Path('artifacts/south-multifloor-20261105');r=Path('artifacts/south-repair-20261105');fig,axes=plt.subplots(1,2,figsize=(18,9))
def parts(g):return [g] if g.geom_type=='Polygon' else [p for x in getattr(g,'geoms',[]) for p in parts(x)]
for f,ax in zip(['2F','5F'],axes):
 d=json.load(open(old/(f+'-plan.json')));s=json.load(open(old/(f+'-source.json')));outer=unary_union([Polygon(p['outer']) for p in d['slabs']]);rails=[LineString(i['points']) for i in s['items'] if i['role']=='railing'];net=unary_union([outer.boundary]+rails);connect=[]
 for i,l in enumerate(rails):
  others=unary_union([outer.boundary]+[q for k,q in enumerate(rails) if k!=i])
  for p in [Point(l.coords[0]),Point(l.coords[-1])]:
   q=nearest_points(p,others)[1]
   if .01<p.distance(q)<500:connect.append(LineString([p,q]))
 
 if f=='2F':
  rail=rails[10];ps=list(rail.coords);ii=min(range(len(ps)),key=lambda i:ps[i][0]);point=Point(ps[ii]);connect.append(LineString([point,nearest_points(point,outer.boundary)[1]]))
 regions=list(polygonize(unary_union([set_precision(x,.05) for x in [outer.boundary]+rails+connect])))
 candidates=[p for p in regions if p.area>1e6 and p.difference(outer).area>p.area*.95]
 print(f,'candidates',[(k,round(p.area/1e6,2),tuple(round(x) for x in p.bounds)) for k,p in enumerate(candidates)])
 new=unary_union([outer]+candidates)
 # Keep explicitly drawn courtyard voids; original slab contours may overlap.
 holes=unary_union([Polygon(h) for p in d['slabs'] for h in p['holes']]);new=new.difference(holes)
 json.dump({'floor':f,'polygons':[{'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]} for p in parts(new)],'added_area':new.difference(unary_union([Polygon(p['outer'],p['holes']) for p in d['slabs']])).area,'candidates':[{'area':p.area,'bounds':p.bounds} for p in candidates]},open(r/(f+'-repair-slab-plan.json'),'w'))
 for p in parts(new):
  ax.fill(*p.exterior.xy,color='#ddddbb')
  for h in p.interiors:ax.fill(*h.xy,color='white')
 for l in rails:ax.plot(*l.xy,color='green',lw=.8)
 for i,p in enumerate(candidates):ax.text(p.representative_point().x,p.representative_point().y,str(i),color='red')
 ax.set_aspect('equal');ax.set_title(f);ax.set_xlim(10000,150000);ax.set_ylim(15000,115000)
fig.savefig(r/'slab-candidates.png',dpi=140)
