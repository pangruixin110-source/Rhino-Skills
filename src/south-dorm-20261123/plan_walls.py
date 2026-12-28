import json,collections,math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union,polygonize,nearest_points
from shapely import set_precision
w=Path(__file__).resolve().parent;j=json.loads((w/'survey.json').read_text());OX=2258476.371016913;OY=-2524377.882485246

def xy(r):return [(x-OX,y-OY)for x,y,z in r['points']]
lines=[set_precision(LineString(xy(r)),1.0)for r in j['leaves']if r['layer']=='建-墙-砖'and'points'in r and r['length']>1]
regions=list(polygonize(unary_union(lines)));walls=[p for p in regions if p.buffer(-350).is_empty];rooms=[p for p in regions if not p.buffer(-350).is_empty];wall=unary_union(walls);print('regions',len(regions),'walls',len(walls),'rooms',[(round(p.area),list(p.bounds))for p in rooms])
# Recover strips expressed by paired open wall faces, without inventing wall thickness.
axis={0:[],1:[]}
for ln in lines:
 for p,q in zip(list(ln.coords),list(ln.coords)[1:]):
  dx=q[0]-p[0];dy=q[1]-p[1]
  if abs(dy)<.2 and abs(dx)>20:axis[0].append((round((p[1]+q[1])/2,1),min(p[0],q[0]),max(p[0],q[0])))
  if abs(dx)<.2 and abs(dy)>20:axis[1].append((round((p[0]+q[0])/2,1),min(p[1],q[1]),max(p[1],q[1])))
strips=[]
for ax,ls in axis.items():
 for k,a in enumerate(ls):
  for b in ls[k+1:]:
   dist=abs(a[0]-b[0]);lo=max(a[1],b[1]);hi=min(a[2],b[2])
   if min(abs(dist-t)for t in [100,200,300])<.2 and hi-lo>20:
    strips.append(box(lo,min(a[0],b[0]),hi,max(a[0],b[0]))if ax==0 else box(min(a[0],b[0]),lo,max(a[0],b[0]),hi))
wall=unary_union([wall,*strips]);print('paired strips',len(strips),'wall area',wall.area/1e6)
# Individual terminal door symbols, keyed by complete nested instance path.
doors=[]
for i in j['instances']:
 rr=[r for r in j['leaves']if r.get('path')==i['path']and r['layer']=='建-门'and'points'in r]
 if not rr:continue
 arcs=[r for r in rr if'arc'in r]+[seg for r in rr for seg in r.get('segments',[])if'arc'in seg];key='/'.join(i['path']);segs=[]
 if arcs:
  for r in arcs:
   a=r['arc'];center=Point(a['center'][0]-OX,a['center'][1]-OY);ends=[Point(p[0]-OX,p[1]-OY)for p in a['ends']]
   # The closed endpoint is nearest an actual jamb: inspect both against wall boundary.
   candidates=[LineString([center.coords[0],p.coords[0]])for p in ends]
   def score(line):
    inner=LineString([line.interpolate(.05,normalized=True),line.interpolate(.95,normalized=True)])
    return inner.intersection(wall.buffer(10)).length/line.length*1000+wall.distance(Point(line.coords[-1]))+wall.distance(Point(line.coords[0]))
   chosen=min(candidates,key=score);ps=list(chosen.coords);dx=ps[-1][0]-ps[0][0];dy=ps[-1][1]-ps[0][1]
   if abs(dx)<1:ps=[((ps[0][0]+ps[1][0])/2,p[1])for p in ps]
   if abs(dy)<1:ps=[(p[0],(ps[0][1]+ps[1][1])/2)for p in ps]
   segs.append(LineString(ps))
  typ='double-swing'if len(arcs)==2 else'swing'
  if len(arcs)==2:segs=[LineString([(a['arc']['center'][0]-OX,a['arc']['center'][1]-OY)for a in arcs])]
  if any(r.get('segments')for r in rr):segs=[LineString(xy(next(r for r in rr if r.get('linear')and r.get('length',0)>500)))]
 elif any(r.get('closed')for r in rr):
  # Sliding door symbol has two overlapping slim rectangular leaves; align to its principal long axis.
  allp=[p for r in rr for p in xy(r)];xs=[p[0]for p in allp];ys=[p[1]for p in allp];cx=(min(xs)+max(xs))/2;cy=(min(ys)+max(ys))/2
  if max(xs)-min(xs)>max(ys)-min(ys):segs=[LineString([(min(xs),cy),(max(xs),cy)])]
  else:segs=[LineString([(cx,min(ys)),(cx,max(ys))])]
  typ='sliding'
 else:
  # Explicit isolated door baseline, no opening arc or sliding leaves.
  segs=[LineString(xy(r))for r in rr if r.get('linear')and r.get('length',0)>500];typ='baseline-opening'
  if not segs:continue
 for seg in segs:
  # Extend the plane of the opening across the measured wall strip. Determine thickness by nearby wall edges.
  # All standard door jambs are 200mm in this drawing; calculate normal across actual jamb points below.
  pass
 doors.append({'key':key,'name':i['name'],'type':typ,'segments':[list(s.coords)for s in segs],'arcs':len(arcs),'bbox':[[i['bbox'][0][0]-OX,i['bbox'][0][1]-OY],[i['bbox'][1][0]-OX,i['bbox'][1][1]-OY]]})
def snapgap(seg):
 ps=list(seg.coords);p=np.array(ps[0]);q=np.array(ps[-1]);u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]]);L=seg.length;options=[]
 for offset in [0,-25,25,-50,50,-100,100]:
  start=p-u*2000+n*offset;end=q+u*2000+n*offset;line=LineString([start,end]);inter=wall.intersection(line);gs=[inter]if inter.geom_type=='LineString'else[a for a in getattr(inter,'geoms',[])if a.geom_type=='LineString']
  intervals=sorted((min((np.array(c)-p)@u for c in g.coords),max((np.array(c)-p)@u for c in g.coords))for g in gs if not g.is_empty)
  for a,b in zip(intervals,intervals[1:]):
   lo=a[1];hi=b[0];width=hi-lo
   if not 300<width<2100 or abs((lo+hi)/2-L/2)>max(400,L*.6):continue
   score=abs((lo+hi)/2-L/2)+abs(width-L)*.15+abs(offset)*.1
   options.append((score,lo,hi,offset))
 if not options:raise ValueError('No bounded wall opening near '+str(ps))
 _,lo,hi,offset=min(options);return LineString([p+u*lo+n*offset,p+u*hi+n*offset])
for d in doors:
 original=d['segments'];segs=[LineString(s)if d['type']=='sliding'else snapgap(LineString(s))for s in original];unique=[]
 for seg in segs:
  if not any(seg.hausdorff_distance(x)<.2 for x in unique):unique.append(seg)
 d['symbol_segments']=original;d['segments']=[list(x.coords)for x in unique]

# Build door cuts to span jamb faces, using CAD end caps near each closed baseline.
cutdoors=[]
for d in doors:
 ds=[]
 for coords in d['segments']:
  s=LineString(coords);p=np.array(coords[0]);q=np.array(coords[-1]);u=(q-p)/np.linalg.norm(q-p);n=np.array([-u[1],u[0]])
  # Baseline lies along one jamb face in swing symbols. Search original wall vertices close to both ends.
  vals=[]
  for ln in lines:
   for v in ln.coords:
    a=np.array(v)-p;t=a@u;off=a@n
    if min(abs(t),abs(t-s.length))<60 and abs(off)<450:vals.append(off)
  lo=min(vals)if vals else-100;hi=max(vals)if vals else 100
  # Ignore far unrelated faces, retain the 200mm strip contiguous with the symbol baseline.
  candidates=sorted(set(round(v,1)for v in vals));pairs=[(a,b)for a in candidates for b in candidates if 95<=b-a<=310 and a<=50 and b>=-50]
  if pairs:lo,hi=min(pairs,key=lambda ab:abs((ab[1]-ab[0])-200)+abs((ab[0]+ab[1])/2)*.01)
  else:lo,hi=-110,110
  ps=[p+u*1+n*(lo-1),q-u*1+n*(lo-1),q-u*1+n*(hi+1),p+u*1+n*(hi+1)]
  # Use actual opening width; 1mm extension outward on tangent avoids remnant jamb slivers.
  ps=[p-u*1+n*(lo-1),q+u*1+n*(lo-1),q+u*1+n*(hi+1),p-u*1+n*(hi+1)]
  poly=Polygon(ps);ds.append(poly)
 d['cut']=set_precision(unary_union(ds),1.0);cutdoors.append(d['cut'])
# Each window nested instance has six curves; world bbox defines full opening through 200mm wall.
wins=[]
for i in j['instances']:
 if i['layer']!='建-窗':continue
 rr=[r for r in j['leaves']if r.get('path')==i['path']and'points'in r]
 if not rr:continue
 xs=[x-OX for r in rr for x,y,z in r['points']];ys=[y-OY for r in rr for x,y,z in r['points']];wins.append(set_precision(box(min(xs),min(ys)-1,max(xs),max(ys)+1),1.0))
assert len(wins)==2
# Fill missing door/window strips at upper levels, while using existing CAD wall outlines for jambs.
base=unary_union([wall,*cutdoors,*wins]);dc=unary_union(cutdoors);wc=unary_union(wins)
levels=[(0,1200,base.difference(dc)),(1200,2200,base.difference(unary_union([dc,wc]))),(2200,2400,base.difference(wc)),(2400,3300,base)]

def polys(g):return [g]if g.geom_type=='Polygon'else[q for q in g.geoms if q.geom_type=='Polygon']
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(x.coords)for x in p.interiors]}
components=[]
for region in polys(base):
 levs=[(z0,z1,g.intersection(region))for z0,z1,g in levels];caps=[{'z':0,'polygons':[ser(p)for p in polys(levs[0][2])]}, {'z':3300,'polygons':[ser(p)for p in polys(levs[-1][2])]}]
 for a,b in zip(levs,levs[1:]):
  for delta in [a[2].difference(b[2]),b[2].difference(a[2])]:
   if not delta.is_empty:caps.append({'z':a[1],'polygons':[ser(p)for p in polys(delta)]})
 components.append({'levels':[{'z0':a,'z1':b,'polygons':[ser(p)for p in polys(g)]}for a,b,g in levs],'caps':caps,'expected_volume':sum((b-a)*g.area for a,b,g in levs)})
plan={'cad_origin':[OX,OY],'model_origin':[80547.834868,87816.7729203],'components':components,'walls':[ser(p)for p in polys(wall)],'full_wall':[ser(p)for p in polys(base)],'levels':[{'z0':z0,'z1':z1,'polygons':[ser(p)for p in polys(g)]}for z0,z1,g in levels],'doors':[{k:v for k,v in d.items()if k!='cut'}|{'cut':[ser(p)for p in polys(d['cut'])]}for d in doors],'windows':[ser(p)for p in wins],'expected_wall_volume':sum((z1-z0)*g.area for z0,z1,g in levels),'wall_area':base.area};(w/'wall-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));print('doors',collections.Counter(d['type']for d in doors),'window2',len(wins),'wall_m2',base.area/1e6)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(13,10))
for p in polys(wall):ax.fill(*p.exterior.xy,color='gray',alpha=.7)
for d in doors:
 for p in polys(d['cut']):ax.fill(*p.exterior.xy,color='blue'if d['type']=='sliding'else'red',alpha=.6)
for p in wins:ax.fill(*p.exterior.xy,color='green')
for k,d in enumerate(doors):c=d['cut'].centroid;ax.text(c.x,c.y,str(k),fontsize=7)
ax.set_aspect('equal');fig.tight_layout();fig.savefig(w/'wall-opening-plan.png',dpi=150)
