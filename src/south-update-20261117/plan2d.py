import json,math
from pathlib import Path
from collections import Counter
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box,GeometryCollection
from shapely.ops import unary_union,polygonize,linemerge
from shapely import make_valid,set_precision
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path('.//artifacts/south-update-20261117');names=['B1','GF','1F','2F','3F','4F','5F','6F','RF']
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for x in getattr(g,'geoms',[]) for p in polys(x)]
def lines(g):
 if g.is_empty:return []
 if g.geom_type=='LineString':return [g]
 return [p for x in getattr(g,'geoms',[]) for p in lines(x)]
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]}
def fit_arc(c):
 ps=np.array(c['points']);
 if len(ps)<5 or c['closed']:return None
 a=ps[0];b=ps[len(ps)//2];e=ps[-1]
 try:cen=np.linalg.solve(2*np.array([b-a,e-a]),np.array([np.dot(b,b)-np.dot(a,a),np.dot(e,e)-np.dot(a,a)]))
 except np.linalg.LinAlgError:return None
 rad=float(np.linalg.norm(cen-a));err=np.max(np.abs(np.linalg.norm(ps-cen,axis=1)-rad))
 if err<.5 and 250<rad<2500:return {'center':list(cen),'radius':rad,'ends':[list(a),list(e)]}
 return None
summ=[];fig,axes=plt.subplots(3,3,figsize=(22,22))
for name,ax in zip(names,axes.flat):
 d=json.load(open(root/(name+'-source.json')));frame=box(0,0,168200,118800);items=d['items'];windows=[make_valid(Polygon(i['points'])) for i in items if i['role']=='window' and Polygon(i['points']).area>100]
 # Additional unblocked window outlines are accepted only as narrow enclosed regions outside known symbols.
 wr=[LineString(i['points']) for i in items if i['role']=='window_raw'];known=unary_union(windows)
 if wr:
  wp=list(polygonize(unary_union([set_precision(x,.05) for x in wr])))
  windows.extend(p for p in wp if 10000<p.area<1e7 and p.buffer(-250).is_empty and p.difference(known.buffer(1)).area>p.area*.8)
 doorlines=[];ambiguous=0
 groups=list(d['door_groups']);raw=[i for i in items if i['role']=='door_raw']
 if raw:groups.append({'source':'unblocked','curves':[dict(i,linear=LineString(i['points']).hausdorff_distance(LineString([i['points'][0],i['points'][-1]]))<.02) for i in raw]})
 for group in groups:
  cs=group['curves'];linear=[LineString(c['points']) for c in cs if c.get('linear') and not c['closed'] and LineString(c['points']).length>.1];loops=[make_valid(Polygon(c['points'])) for c in cs if c['closed'] and len(c['points'])>3];loops+=list(polygonize(unary_union([set_precision(l,.02) for l in linear]))) if linear else []
  leaf=unary_union(loops);boundary=leaf.boundary
  selected=[l for l in linear if l.length>250 and (leaf.is_empty or boundary.distance(l.interpolate(.5,normalized=True))>.1)]
  # Open polycurves can contain straight baselines alongside an arc; accept long straight segments away from leaf rectangles.
  for c in cs:
   if not c['closed'] and not c.get('linear') and 'arc' not in c:
    ps=c['points']
    for a,b in zip(ps,ps[1:]):
     l=LineString([a,b])
     if 500<l.length<=3000 and (leaf.is_empty or boundary.distance(l.interpolate(.5,normalized=True))>.1):selected.append(l)
  doorlines.extend(selected)
  for c in cs:
   a=c.get('arc') or fit_arc(c)
   if not a or not 250<a['radius']<2500:continue
   ends=a['ends'];ds=[leaf.distance(Point(p)) for p in ends]
   if leaf.is_empty or abs(ds[0]-ds[1])<.1:ambiguous+=1;continue
   p=ends[0] if ds[0]>ds[1] else ends[1];l=LineString([a['center'],p])
   if any(l.difference(s.buffer(1,cap_style='flat')).length<1 for s in selected):continue
   doorlines.append(l)
 # Remove coincident symbol duplication and merge contiguous collinear leaves into full door spans.
 unique=unary_union([set_precision(l,.05) for l in doorlines]);merged=linemerge(unique) if unique.geom_type!='LineString' else unique
 doors=[l.simplify(.1) for l in lines(merged) if l.length>250 and l.length<6000 and len(l.simplify(.1).coords)==2]
 # Wall region from closed profiles and node-connected double lines. No generic default thickness is assigned.
 walls=[i for i in items if i['role']=='wall'];ends=[];segs=[];closed=[]
 for i in walls:
  ps=i['points'];segs.extend(LineString([a,b]) for a,b in zip(ps,ps[1:]) if math.dist(a,b)>.001)
  if i['closed']:closed.extend(polys(make_valid(Polygon(ps))))
  else:
   for side in [0,-1]:
    p=ps[side];q=ps[1 if side==0 else -2];v=np.array(p)-np.array(q);ll=np.linalg.norm(v)
    if ll>1e-6:ends.append((p,list(v/ll)))
   if len(ps)>2 and .01<math.dist(ps[0],ps[-1])<=650:segs.append(LineString([ps[0],ps[-1]]))
 for j,(p,t) in enumerate(ends):
  cand=[]
  for k,(q,u) in enumerate(ends):
   if k<=j:continue
   dist=math.dist(p,q)
   if dist<2 and dist>.001:segs.append(LineString([p,q]));continue
   if not 50<=dist<=650:continue
   v=(np.array(q)-p)/dist
   if abs(np.dot(t,v))<.15 and abs(np.dot(u,v))<.15:cand.append((dist,k))
  if cand:
   dist,k=min(cand);segs.append(LineString([p,ends[k][0]]))
 network=unary_union([set_precision(l,.05) for l in segs]);regions=list(polygonize(network));thin=[p for p in regions if p.area>1 and p.buffer(-350).is_empty]
 wall=unary_union(closed+thin).intersection(frame)
 rejected_doors=[l for l in doors if any(wall.distance(Point(p))>350 for p in [l.coords[0],l.coords[-1]])]
 doors=[l for l in doors if l not in rejected_doors]
 win=unary_union(windows).intersection(frame);door=unary_union([l.buffer(100,cap_style='flat',join_style='mitre') for l in doors]).intersection(frame)
 full=set_precision(unary_union([wall,win,door]),.05).buffer(.6,join_style='mitre').buffer(-.6,join_style='mitre').intersection(frame);full=set_precision(full,.05)
 h=max(300,d['height']-300);levels=[(0,900,full.difference(door)),(900,2200,full.difference(unary_union([door,win]))),(2200,h-650,full.difference(win)),(h-650,h,full)]
 components=[]
 for c in polys(full):
  if c.area<10:continue
  gs=[set_precision(g.intersection(c),.05) for a,b,g in levels];ls=[{'z0':a,'z1':b,'polygons':[ser(p) for p in polys(g) if p.area>.01]} for (a,b,_),g in zip(levels,gs)];caps=[{'z':0,'polygons':[ser(p) for p in polys(gs[0]) if p.area>.01]},{'z':h,'polygons':[ser(p) for p in polys(gs[-1]) if p.area>.01]}]
  for k in range(3):
   for g in [gs[k].difference(gs[k+1]),gs[k+1].difference(gs[k])]:caps.append({'z':levels[k][1],'polygons':[ser(p) for p in polys(g) if p.area>.01]})
  components.append({'levels':ls,'caps':caps,'expected_volume':sum(g.area*(b-a) for (a,b,_),g in zip(levels,gs))})
 # Slab contours are joined geometrically, including the open 1F perimeter within drafting tolerance.
 sl=[i for i in items if i['role']=='slab'];slines=[]
 for i in sl:
  ps=i['points'];slines.append(LineString(ps))
  if not i['closed'] and len(ps)>3 and math.dist(ps[0],ps[-1])<1000:slines.append(LineString([ps[-1],ps[0]]))
 loops=list(polygonize(unary_union([set_precision(x,.05) for x in slines]))) if slines else []
 # Use source closed loops by containment parity, preserve interior openings.
 sourcepolys=[make_valid(Polygon(i['points'])) for i in sl if i['closed'] and Polygon(i['points']).area>100]
 if loops:
  large=max(loops,key=lambda p:p.area)
  if large.area>max([p.area for p in sourcepolys] or [0])+max(10000,large.area*1e-5):sourcepolys.append(Polygon(large.exterior))
 slab=GeometryCollection()
 for p in sorted(sourcepolys,key=lambda p:-p.area):slab=slab.symmetric_difference(p)
 slab=slab.intersection(frame)
 envelope=unary_union([Polygon(p.exterior) for p in polys(full) if Polygon(p.exterior).area>5e6]).intersection(frame)
 out={'name':name,'height':d['height'],'wall_height':h,'z':d['z'],'components':components,'windows':[ser(p.intersection(frame)) for p in windows if not p.intersection(frame).is_empty and p.intersection(frame).geom_type=='Polygon'],'doors':[list(l.coords) for l in doors],'slabs':[ser(p) for p in polys(slab)],'envelope':[ser(p) for p in polys(envelope)],'railing':[i['points'] for i in items if i['role']=='railing'],'column':[i for i in items if i['role']=='column'],'ambiguous_arcs':ambiguous,'rejected_door_candidates':len(rejected_doors)}
 json.dump(out,open(root/(name+'-plan.json'),'w'))
 for p in polys(full):
  ax.fill(*p.exterior.xy,color='#777777')
  for hole in p.interiors:ax.fill(*hole.xy,color='white')
 for p in polys(win):ax.fill(*p.exterior.xy,color='cyan')
 for l in doors:ax.plot(*l.xy,color='orange',lw=1)
 if not slab.is_empty:
  for p in polys(slab):ax.plot(*p.exterior.xy,color='blue',lw=.4)
 ax.set_aspect('equal');ax.set_title(name);ax.set_xlim(0,168200);ax.set_ylim(0,118800)
 summ.append({'floor':name,'walls':len(components),'doors':len(doors),'windows':len(windows),'slab_area_m2':slab.area/1e6,'wall_area_m2':wall.area/1e6,'ambiguous_arcs':ambiguous,'rejected_door_candidates':len(rejected_doors)})
json.dump(summ,open(root/'plan-summary.json','w'),indent=2);print(summ);fig.savefig(root/'all-floor-plans.png',dpi=150)
