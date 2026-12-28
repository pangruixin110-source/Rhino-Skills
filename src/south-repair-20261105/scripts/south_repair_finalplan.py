import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union,polygonize,nearest_points
from shapely import set_precision,make_valid
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
old=Path('artifacts/south-multifloor-20261105');r=Path('artifacts/south-repair-20261105')
def ps(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for q in getattr(g,'geoms',[]) for p in ps(q)]
def load(f):return json.load(open(old/(f+'-plan.json')))
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]}
plans={}
# 2F: same drawn platform perimeter as 1F, verified against the 2F outer railing.
p=load('2F');existing=set_precision(unary_union([Polygon(q['outer'],q['holes']) for q in p['slabs']]),.1);one=set_precision(unary_union([Polygon(q['outer']) for q in load('1F')['slabs']]),.1);field=next(q for q in ps(one.difference(existing)) if q.covers(Point(110000,60000)))
cand=json.load(open(r/'2F-repair-slab-plan.json'))['polygons'] # derive actual enclosed courtyard from rail network independently
s=json.load(open(old/'2F-source.json'));rails=[LineString(i['points']) for i in s['items'] if i['role']=='railing'];net=unary_union([set_precision(x,.05) for x in rails]);voids=[q for q in polygonize(net) if q.area>20e6 and 82000<q.centroid.x<91000 and 75000<q.centroid.y<88000]
# Rail network has ~50mm double-line bands: retain the enclosed interior void.
voids=[q for q in voids if q.area>50e6]
if not voids:
 # Exact inner courtyard outline nodes, completing the opening to the existing slab edge.
 regions=list(polygonize(unary_union([Polygon(p['slabs'][0]['outer']).boundary]+[set_precision(x,.05) for x in rails])))
 voids=[q for q in regions if 50e6<q.area<100e6 and 82000<q.centroid.x<91000 and 75000<q.centroid.y<88000]
void=unary_union(voids);field=make_valid(field.difference(void));plans['2F']={'base':4800,'patches':[ser(q) for q in ps(field)],'basis':'2F original running-track perimeter aligns with 1F exact slab perimeter; fill only east sports-platform missing component; retain enclosed courtyard at west side of sports platform','preserved_voids':[ser(q) for q in ps(void)]}
# 5F: trace the supplied railing's south terrace and return connector, terminating on existing board.
p=load('5F');existing5=set_precision(unary_union([Polygon(q['outer'],q['holes']) for q in p['slabs']]),.1);outer=unary_union([Polygon(q.exterior) for q in ps(existing5)]);
a=nearest_points(Point(46047.8348203171,46316.7729268884),outer.boundary)[1];end=Point(74109.4429991664,53844.0708326055);end=nearest_points(end,outer.boundary)[1]
path=LineString([a,(58250.485326089,46316.759497728),(58250.485326089,31216.772454349),(81649.900368562,31216.772454349),(81649.900368562,46916.772926793),(79360.709175023,46916.772926793),(79360.709175023,49966.772926793),(72935.977011581,49966.772926793),end])
net=unary_union([set_precision(outer.boundary,.1),set_precision(path,.1)]);regions=list(polygonize(net));patch=next(q for q in regions if q.covers(Point(70000,40000)))
# Enclosed lower courtyard is expressed by the rail loop and room edge, not a missing deck.
s=json.load(open(old/'5F-source.json'));rails5=[LineString(i['points']) for i in s['items'] if i['role']=='railing'];originalouter=unary_union([Polygon(q['outer']) for q in p['slabs']]);connect=[]
for i,l in enumerate(rails5):
 others=unary_union([originalouter.boundary]+[q for k,q in enumerate(rails5) if k!=i])
 for pt in [Point(l.coords[0]),Point(l.coords[-1])]:
  q=nearest_points(pt,others)[1]
  if .01<pt.distance(q)<500:connect.append(LineString([pt,q]))
reg=list(polygonize(unary_union([set_precision(x,.05) for x in [originalouter.boundary]+rails5+connect])));void5=next(q for q in reg if q.area>100e6 and q.covers(Point(50000,56000)))
patch=patch.difference(existing5).difference(void5)
plans['5F']={'base':15800,'patches':[ser(q) for q in ps(patch)],'basis':'Original 5F south terrace railing outer edge and return connector; southern edge matches 4F drawn board. Preserve lower courtyard enclosed by railing and classroom edge. Dormitory left unchanged.','preserved_voids':[ser(void5)]}
# Source running track: largest five closed outlines are its lane contours.
s=json.load(open(r/'2F-all-source.json'));track=[]
for i in s:
 if i['layer']=='Z-SITE-SPRT(体育活动场地)' and i['closed']:
  q=make_valid(Polygon(i['points']))
  if q.geom_type=='Polygon' and 2e9<q.area<4e9:track.append(q)
track.sort(key=lambda q:q.area);assert len(track)==5
plans['sports']={'outer':ser(track[-1]),'inner':ser(track[0]),'lane_contours':[list(q.exterior.coords) for q in track]}
json.dump(plans,open(r/'repair-plan.json','w'),ensure_ascii=False,indent=2)
fig,axes=plt.subplots(1,2,figsize=(18,9))
for f,ax in zip(['2F','5F'],axes):
 p=load(f);existing=unary_union([Polygon(q['outer'],q['holes']) for q in p['slabs']]);patch=unary_union([Polygon(q['outer'],q['holes']) for q in plans[f]['patches']]);new=unary_union([existing,patch]);
 for q in ps(new):
  ax.fill(*q.exterior.xy,color='#e5e5d4')
  for h in q.interiors:ax.fill(*h.xy,color='white')
 for q in ps(patch):
  ax.fill(*q.exterior.xy,color='#e8ab70')
  for h in q.interiors:ax.fill(*h.xy,color='white')
 src=json.load(open(old/(f+'-source.json')))
 for i in src['items']:
  if i['role']=='railing':ax.plot(*zip(*i['points']),color='green',lw=.6)
 ax.set_aspect('equal');ax.set_xlim(10000,150000);ax.set_ylim(15000,115000);ax.set_title(f+' repaired: orange = additions')
 print(f,'added_m2',patch.area/1e6,'parts',len(ps(patch)),'new_m2',new.area/1e6,'voids',[(Polygon(q['outer'],q['holes']).area/1e6) for q in plans[f]['preserved_voids']])
fig.savefig(r/'repair-plan.png',dpi=140)
