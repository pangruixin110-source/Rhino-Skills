import json,numpy as np,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
from shapely import set_precision
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).parent;J=json.load(open(W/'grandstairs-lines.json'))['3F'];o=J[81]['points'][0];ps=lambda i,k:J[i]['points'][k]
outer=[ps(73,0),ps(78,-1),ps(62,0),ps(62,-1),ps(66,-1),ps(82,0),ps(65,0),ps(61,-1),ps(73,0)]
# Source indices61/62 are short closing treads; 65/66 are outer fan edges; 82 is playground boundary.
poly=Polygon(outer);assert poly.is_valid
ls=[LineString(r['points'])for r in J];ls +=[LineString([outer[0],outer[7]]),LineString([outer[1],outer[2]])]
# Node the CAD lines with their measured 0.01mm drafting coincidence, adding only short endpoint-to-segment connectors.
from shapely.ops import nearest_points
connect=[]
for i,l in enumerate(ls):
 for pp in [Point(l.coords[0]),Point(l.coords[-1])]:
  for j,m in enumerate(ls):
   if i==j:continue
   dd=pp.distance(m)
   if 1e-9<dd<.01:
    q=m.interpolate(m.project(pp));connect.append(LineString([pp,q]))
network=unary_union(ls+connect);regions=[p for p in polygonize(network)if poly.buffer(.01).covers(p.representative_point())and p.area>1]
fig,ax=plt.subplots(figsize=(11,12));rows=[]
for i,p in enumerate(regions):
 ax.fill(*p.exterior.xy,alpha=.25);c=p.representative_point();ax.text(c.x,c.y,str(i),fontsize=7);rows.append({'index':i,'outer':list(p.exterior.coords),'holes':[list(q.coords)for q in p.interiors],'area':p.area,'centroid':list(c.coords)[0]})
for r in J:ax.plot([p[0]for p in r['points']],[p[1]for p in r['points']],color='gray',lw=.5)
ax.plot(*poly.exterior.xy,color='red');ax.set_aspect('equal');fig.savefig(W/'stair-regions.png',dpi=170)
print('regions',len(regions),'area',sum(p.area for p in regions)/1e6,'outer',poly.area/1e6,'uncovered',poly.difference(unary_union(regions)).area/1e6)
(W/'stair-regions.json').write_text(json.dumps({'outer':outer,'regions':rows},ensure_ascii=False,indent=2))
