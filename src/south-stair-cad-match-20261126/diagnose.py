import json,math,numpy as np
from pathlib import Path
from shapely.geometry import LineString,Point,Polygon,MultiPoint
from shapely.ops import unary_union,polygonize,snap
W=Path(__file__).resolve().parent;C=json.loads((W/'cad-plans.json').read_text())['floors']['3F'];B=json.loads(Path('artifacts/south-landscape-stairs-20261126/grand-plan.json').read_text())['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V'])
def uv(p):return[float(np.dot(np.array(p)-O,U)),float(np.dot(np.array(p)-O,V))]
segs=[]
for r in C:
 if r['layer']!='建-墙-砖':continue
 ps=[uv(p)for p in r['points']]
 for a,b in zip(ps,ps[1:]):
  if math.dist(a,b)>.001:segs.append(LineString([a,b]))
# Node CAD intersections including tiny endpoint gaps, keeping a record of actual displacement.
adjusted=[];corrections=[]
for i,l in enumerate(segs):
 ps=list(l.coords)
 for e,p in enumerate(ps):
  candidates=[]
  for j,m in enumerate(segs):
   if i==j:continue
   q=m.interpolate(m.project(Point(p)));d=Point(p).distance(q)
   if 1e-7<d<.05:candidates.append((d,q.x,q.y,j))
  if candidates:
   d,x,y,j=min(candidates);ps[e]=(x,y);corrections.append({'segment':i,'endpoint':e,'distance':d,'target':j})
 adjusted.append(LineString(ps))
u=unary_union(adjusted);ps=list(polygonize(u));print('cells',len(ps),'corrections',len(corrections),'maxcorrection',max([c['distance']for c in corrections]or[0]))
# Tiny snapping to exact candidate vertices resolves near-coincident CAD draft endpoints.
if len(ps)<40:u=unary_union([snap(l,u,.05)for l in adjusted]);ps=list(polygonize(u))
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(16,10));rows=[]
for i,p in enumerate(ps):
 if p.area<.01:continue
 rp=p.representative_point();rows.append({'index':i,'area':p.area,'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors],'representative':[rp.x,rp.y]});ax.fill(*p.exterior.xy,alpha=.3);ax.text(rp.x,rp.y,str(i),fontsize=9)
for l in segs:ax.plot(*l.xy,c='black',lw=.6)
ax.set_aspect('equal');fig.savefig(W/'cad-regions.png',dpi=150);(W/'cad-3F-regions.json').write_text(json.dumps({'basis':B,'regions':rows,'corrections':corrections},indent=2));print([(r['index'],round(r['area']/1e6,3),[round(x)for x in r['representative']])for r in rows])
