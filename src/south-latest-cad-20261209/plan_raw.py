import json,math,importlib.util,collections
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box,GeometryCollection
from shapely.ops import unary_union,polygonize,linemerge
from shapely import make_valid,set_precision
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).parent;GRID=.001;ZONE=unary_union([Polygon(a['outer'],a['holes']) for a in json.loads((W.parent/'south-mcp-production-20261209/dorm-coordinated-plan.json').read_text())['drop']['site']]).buffer(.005);FRAME=box(0,0,168200,118800)
sp=importlib.util.spec_from_file_location('planner',W.parents[1]/'skills/rhino-planar-solids/scripts/plan_stages.py');planner=importlib.util.module_from_spec(sp);sp.loader.exec_module(planner)
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return[g]
 return[p for x in getattr(g,'geoms',[])for p in polys(x)]
def lines(g):
 if g.is_empty:return[]
 if g.geom_type=='LineString':return[g]
 return[p for x in getattr(g,'geoms',[])for p in lines(x)]
def ser(p):return{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
def quant(g):return set_precision(g,GRID)
def axis(poly):
 rect=poly.minimum_rotated_rectangle;cs=list(rect.exterior.coords);es=[LineString([a,b])for a,b in zip(cs,cs[1:])];j=min(range(4),key=lambda j:es[j].length);return LineString([es[j].interpolate(.5,normalized=True),es[(j+2)%4].interpolate(.5,normalized=True)])
def window_axes(p):
 rect=p.minimum_rotated_rectangle
 if p.symmetric_difference(rect).area<max(1,p.area*1e-6):return[axis(p)]
 # Pair real opposite parallel boundary edges into straight glazed bands, without a world-aligned bounding box.
 cs=list(p.exterior.coords);es=[LineString([a,b])for a,b in zip(cs,cs[1:])];bands=[]
 for i,e in enumerate(es):
  if e.length<400:continue
  a=np.array(e.coords[0]);u=(np.array(e.coords[-1])-a)/e.length;n=np.array([-u[1],u[0]])
  for b in es[i+1:]:
   if b.length<400:continue
   c=np.array(b.coords[0]);v=(np.array(b.coords[-1])-c)/b.length
   if abs(np.dot(u,v))<.999999:continue
   dist=abs(np.dot(c-a,n))
   if not 20<dist<401:continue
   ts=sorted([np.dot(np.array(q)-a,u)for q in b.coords]);lo=max(0,ts[0]);hi=min(e.length,ts[1]);signed=np.dot(c-a,n)
   if hi-lo<400:continue
   aa=a+u*lo;bb=a+u*hi;band=Polygon([aa,bb,bb+n*signed,aa+n*signed])
   if band.intersection(p).area<band.area*.999:continue
   bands.append((band,LineString([aa+n*signed/2,bb+n*signed/2])))
 axes=[]
 for band,l in sorted(bands,key=lambda x:-x[1].length):
  if not any(l.difference(x.buffer(.1)).length<.1 for x in axes):axes.append(l)
 return axes
out={};summary=[];fig,axs=plt.subplots(2,4,figsize=(28,12));diagnostics=[]
for fl,ax in zip(['B1','GF','1F','2F','3F','4F','5F','6F'],axs.flat):
 d=json.load(open(W/(fl+'-source.json')));region=FRAME if fl in ['B1','GF','1F','2F']else FRAME.difference(ZONE);items=d['items'];winputs=[];window_groups=[]
 for i in items:
  if i['role']not in ['window','window_raw']:continue
  if i['role']=='window':
   curves=[LineString(c['points'])for c in i['curves']if len(c['points'])>1];pp=list(polygonize(unary_union([quant(c)for c in curves])));p=unary_union([q for q in pp if q.area>1 and q.buffer(-250).is_empty])
   if p.is_empty:
    continue
   winputs.extend(polys(p)); window_groups.extend((q,i['source']) for q in polys(p))
 raw=[LineString(i['points'])for i in items if i['role']=='window_raw'and len(i['points'])>1]
 if raw:winputs.extend(q for q in polygonize(unary_union([quant(c)for c in raw]))if q.area>1 and q.buffer(-250).is_empty)
 win=quant(unary_union(winputs).intersection(region));wp=polys(win);axes=[];span_sources=[]
 for i,(p,source) in enumerate(window_groups+[(a,'layer-network') for a in wp]):
  p=p.intersection(region)
  if p.is_empty or p.geom_type!='Polygon':continue
  aa=window_axes(p)
  if not aa:diagnostics.append({'floor':fl,'window_no_axis':i,'polygon':ser(p)})
  for a in aa:
   if not any(a.difference(other.buffer(1)).length<1 for other in axes):
    axes.append(a);span_sources.append({'path':source,'axis':list(a.coords),'domain':ser(p)})
 wallitems=[i for i in items if i['role']=='wall'];closed=[];segs=[];ends=[];arcs=[]
 def collect(c):
  if 'arc'in c:arcs.append(c['arc'])
  for cc in c.get('segments',[]):collect(cc)
 for i in wallitems:
  collect(i);ps=i['points'];segs.extend(LineString([a,b])for a,b in zip(ps,ps[1:])if math.dist(a,b)>.00001)
  if i['closed']:closed.extend(polys(make_valid(Polygon(ps))))
  else:
   for side in [0,-1]:
    p=np.array(ps[side]);q=np.array(ps[1 if side==0 else-2]);v=p-q;ll=np.linalg.norm(v)
    if ll>1e-6:ends.append((p,v/ll))
   if len(ps)>2 and .001<math.dist(ps[0],ps[-1])<=650:segs.append(LineString([ps[0],ps[-1]]))
 closures=[]
 for j,(p,t)in enumerate(ends):
  cand=[]
  for k,(q,u)in enumerate(ends[j+1:],j+1):
   dist=np.linalg.norm(p-q)
   if .0001<dist<2:segs.append(LineString([p,q]));closures.append([list(p),list(q)]);continue
   if not 50<=dist<=650:continue
   v=(q-p)/dist
   if abs(np.dot(t,v))<.15 and abs(np.dot(u,v))<.15:cand.append((dist,k))
  if cand:
   dist,k=min(cand);l=LineString([p,ends[k][0]]);segs.append(l);closures.append(list(l.coords))
 regions=list(polygonize(unary_union([quant(s)for s in segs])));thin=[p for p in regions if p.area>1 and p.buffer(-350).is_empty];wall=quant(unary_union(closed+thin).intersection(region))
 groups=list(d['door_groups']);raw=[i for i in items if i['role']=='door_raw']
 if raw:groups.append({'source':'unblocked','curves':raw})
 doorlines=[]
 for group in groups:
  cs=group['curves'];linear=[LineString(c['points'])for c in cs if c.get('linear')and not c['closed']and len(c['points'])>1];loops=[make_valid(Polygon(c['points']))for c in cs if c['closed']and len(c['points'])>3];loops+=list(polygonize(unary_union([quant(l)for l in linear])))if linear else[];leaf=unary_union(loops);boundary=leaf.boundary
  arcs_g=[q['arc']for c in cs for q in [c]+c.get('segments',[])if 'arc'in q and 250<q['arc']['radius']<2500]
  supports=linear+[LineString(q['points'])for c in cs for q in c.get('segments',[])if q.get('linear')and not q['closed']]
  centers=[a['center']for a in arcs_g]
  selected=[]
  for l in supports:
   if l.length<250:continue
   if arcs_g:
    if all(any(Point(p).distance(Point(c))<.1 for c in centers)for p in l.coords):selected.append(l)
   elif leaf.is_empty or boundary.distance(l.interpolate(.5,normalized=True))>.1:selected.append(l)
  doorlines.extend(selected)
  for a in arcs_g:
   symbol=leaf if not leaf.is_empty else unary_union([l for l in supports if min(Point(a['center']).distance(Point(p))for p in l.coords)<.1])
   ds=[symbol.distance(Point(p))if not symbol.is_empty else 0 for p in a['ends']]
   costs=[wall.distance(Point(p))for p in a['ends']]
   j=(0 if ds[0]>ds[1]else 1)if abs(ds[0]-ds[1])>.1 else min(range(2),key=lambda j:costs[j])
   l=LineString([a['center'],a['ends'][j]])
   if not any(l.difference(t.buffer(.1,cap_style='flat')).length<.1 for t in selected):doorlines.append(l)
  if not arcs_g:
   for q in polys(leaf):
    a=axis(q)
    if 250<a.length<6000 and q.area/a.length<200:doorlines.append(a)
 unique=unary_union([quant(l)for l in doorlines]);merged=linemerge(unique)if unique.geom_type!='LineString'else unique
 doors=[l.simplify(.002)for l in lines(merged)if 250<l.length<6000 and len(l.simplify(.002).coords)==2 and region.covers(l)]
 rejected=[l for l in doors if any(wall.distance(Point(p))>350 for p in l.coords)];doors=[l for l in doors if l not in rejected]
 doorpolys=[];door_depths=[];accepted_doors=[]
 for l in doors:
  a,b=map(np.array,l.coords);u=(b-a)/l.length;n=np.array([-u[1],u[0]]);cand=[]
  for pp in[a-u*30,b+u*30]:
   section=LineString([pp-n*1500,pp+n*1500]).intersection(wall);bands=[]
   for ll in lines(section):
    vv=sorted(np.dot(np.array(q)-pp,n)for q in ll.coords);low,high=vv[0],vv[-1];dist=max(low,0,-high)
    if 49<high-low<651 and dist<151:bands.append((dist,high-low,low,high))
   if bands:cand.append(min(bands))
  if cand:low=min(c[2]for c in cand);high=max(c[3]for c in cand)
  else:continue
  poly=Polygon([a+n*low,b+n*low,b+n*high,a+n*high]);doorpolys.append(poly);accepted_doors.append(l);door_depths.append({'range':[low,high],'jambs':cand})
 doors=accepted_doors
 doorcuts=quant(unary_union(doorpolys));full=quant(unary_union([wall,win,doorcuts]).intersection(region))
 h=d['height'];top=h-(300 if fl=='6F'else 120);sill=0 if fl=='1F'else 900;head=h-830;cuts=sorted(set([0,sill,2200,head,top]));levels=[]
 for a,b in zip(cuts,cuts[1:]):
  remove=[]
  if a<2200:remove.append(doorcuts)
  if a>=sill and a<head:remove.append(win)
  levels.append((a,b,quant(full.difference(unary_union(remove)))))
 comps=[]
 for ci,c in enumerate(polys(full)):
  if c.area<.01:continue
  lvs=[{'z0':a,'z1':b,'polygons':[ser(p)for p in polys(quant(g.intersection(c)))if p.area>1e-8]}for a,b,g in levels];comp=planner.plan_stages(lvs);ox,oy=c.bounds[:2]
  for lv in comp['levels']+comp['caps']:
   for p in lv['polygons']:
    p['outer']=[[x-ox,y-oy]for x,y in p['outer']];p['holes']=[[[x-ox,y-oy]for x,y in q]for q in p['holes']]
  carcs=[dict(ar,center=[ar['center'][0]-ox,ar['center'][1]-oy],ends=[[q[0]-ox,q[1]-oy]for q in ar['ends']])for ar in arcs if Point(ar['center']).distance(c)<ar['radius']+2]
  comps.append({'index':ci,'origin':[ox,oy,d['z']],'component':comp,'arcs':carcs})
 out[fl]={'z':d['z'],'height':h,'wall_top':d['z']+top,'window_sill':d['z']+sill,'window_head':d['z']+head,'components':comps,'window_regions':[ser(p)for p in wp],'window_axes':[list(l.coords)for l in axes],'window_sources':span_sources,'doors':[list(l.coords)for l in doors],'door_depths':door_depths,'door_opening_regions':[ser(p)for p in polys(doorcuts)],'wall_material':[ser(p)for p in polys(wall)],'full_material':[ser(p)for p in polys(full)],'closures':closures,'rejected_doors':[list(l.coords)for l in rejected]}
 for p in polys(full):
  ax.fill(*p.exterior.xy,color='#999999')
  for q in p.interiors:ax.fill(*q.xy,color='white')
 for p in wp:ax.fill(*p.exterior.xy,color='cyan')
 for l in doors:ax.plot(*l.xy,color='orange',lw=1)
 ax.set_aspect('equal');ax.set_xlim(0,168200);ax.set_ylim(0,118800);ax.set_title(fl)
 summary.append({'floor':fl,'wall_components':len(comps),'door_spans':len(doors),'window_regions':len(wp),'window_spans':len(axes),'walls_m2':wall.area/1e6,'window_m2':win.area/1e6,'rejected_doors':len(rejected),'wall_arcs':len(arcs),'closures':len(closures)})
(W/'new-plan.json').write_text(json.dumps(out,ensure_ascii=False));(W/'new-plan-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));(W/'plan-diagnostics.json').write_text(json.dumps(diagnostics,ensure_ascii=False,indent=2));fig.tight_layout();fig.savefig(W/'new-material-plans.png',dpi=160);print(json.dumps(summary,ensure_ascii=False,indent=2));print('diagnostics',len(diagnostics))
