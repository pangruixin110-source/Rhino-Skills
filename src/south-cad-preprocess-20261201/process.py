from pathlib import Path
import json,math,collections,hashlib
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from shapely import make_valid,set_precision
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).parent
src=Path('artifacts/south-update-20261125')
jobs=[json.load(open(src/'new-plan.json'))['1F'],json.load(open('artifacts/south-lower-teaching-walls-20261126/new-plan.json'))['1F']]
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return[g]
 return [p for q in getattr(g,'geoms',[]) for p in polys(q)]
def ser(g):return[{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}for p in polys(g)]
def shape(p):return Polygon(p['outer'],p['holes'])
def clean(g):return set_precision(make_valid(g),.000001)
raw={r:clean(unary_union([shape(p)for j in jobs for p in j[k]]))for r,k in [('wall','wall_material'),('window','window_regions'),('door','door_opening_regions')]}
# This existing source mapping includes all 1F including later-restored lower dormitory teaching rooms.
base=[-.20812734,.77292689] # only phase of local integer-mm lattice; world/frame origin is not translated
nodes={};incident=collections.defaultdict(list)
for role,g in raw.items():
 for p in polys(g):
  for r in [p.exterior,*p.interiors]:
   cs=list(r.coords)
   for a,b in zip(cs,cs[1:]):
    a=tuple(a);b=tuple(b);dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
    typ='h'if abs(dy)<=.02 else 'v'if abs(dx)<=.02 else 'slant'
    if l>.001:
     incident[a].append((typ,role));incident[b].append((typ,role))
# User-confirmed error limits: coordinate displacement 5mm, angle 5deg, dimensional error 5%.
# Coordinate equalities are solved jointly so neighboring classes use identical vertices.
keys=list(incident);ix={p:i for i,p in enumerate(keys)};parents=[list(range(len(keys)))for _ in range(2)]
def find(k,i):
 while parents[k][i]!=i:
  parents[k][i]=parents[k][parents[k][i]];i=parents[k][i]
 return i
def merge(k,a,b):
 aa=find(k,ix[a]);bb=find(k,ix[b]);parents[k][bb]=aa
axis_candidates=[]
for role,g in raw.items():
 for p in polys(g):
  for r in [p.exterior,*p.interiors]:
   cs=list(r.coords)
   for a,b in zip(cs,cs[1:]):
    dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
    if length<=1e-8:continue
    transverse=min(abs(dx),abs(dy));angle=math.degrees(math.atan2(transverse,max(abs(dx),abs(dy))))
    if transverse<=5 and angle<=5 and transverse/length<=.05:
     k=1 if abs(dx)>=abs(dy)else 0;merge(k,tuple(a),tuple(b));axis_candidates.append((role,tuple(a),tuple(b),angle,transverse))
nodes={p:list(p)for p in keys};axis_groups_rejected=0
for k in range(2):
 groups=collections.defaultdict(list)
 for i,p in enumerate(keys):groups[find(k,i)].append(p)
 for group in groups.values():
  values=[p[k]for p in group];center=float(np.median(values));value=base[k]+round(center-base[k])
  if max(abs(value-v)for v in values)>5:axis_groups_rejected+=1;continue
  for p in group:nodes[p][k]=value
# Preserve any source edge whose local move would exceed the confirmed length/angle limits.
for iteration in range(5):
 reverted=0
 for role,g in raw.items():
  for p in polys(g):
   for r in [p.exterior,*p.interiors]:
    cs=list(r.coords)
    for a,b in zip(cs,cs[1:]):
     aa=nodes[tuple(a)];bb=nodes[tuple(b)];l=math.dist(a,b);nl=math.dist(aa,bb)
     if l<1:continue # sub-mm drafting tails are separately checked by whole-envelope topology.
     v=(b[0]-a[0],b[1]-a[1]);nv=(bb[0]-aa[0],bb[1]-aa[1]);ang=math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(v,nv))/(l*nl)))))if nl>1e-9 else 180
     if abs(nl-l)>5 or abs(nl-l)/l>.05 or ang>5 or max(math.dist(a,aa),math.dist(b,bb))>5:
      for q in [tuple(a),tuple(b)]:
       if nodes[q]!=list(q):nodes[q]=list(q);reverted+=1
 if not reverted:break
# Reject coordinate changes that collapse small original features; roll back shared nodes consistently.
rollback=[]
for iteration in range(10):
 bad=[]
 for role,g in raw.items():
  for p in polys(g):
   def rr(r):return[nodes.get(tuple(q),list(q))for q in r.coords]
   q=make_valid(Polygon(rr(p.exterior),[rr(h)for h in p.interiors]))
   if q.geom_type!='Polygon' or q.hausdorff_distance(p)>5 or len(q.interiors)!=len(p.interiors):
    bad.append((role,p))
 if not bad:break
 changed=0
 for role,p in bad:
  for r in [p.exterior,*p.interiors]:
   for a in r.coords:
    if nodes.get(tuple(a))!=list(a):nodes[tuple(a)]=list(a);changed+=1
 rollback.append({'iteration':iteration,'regions':len(bad),'vertices_reverted':changed})
 if not changed:break
moved=[{'from':list(a),'to':b,'distance_mm':math.dist(a,b)}for a,b in nodes.items()if math.dist(a,b)>1e-8]
def mapped(g):
 out=[]
 for p in polys(g):
  def rr(r):return[nodes.get(tuple(q),list(q))for q in r.coords]
  q=Polygon(rr(p.exterior),[rr(h)for h in p.interiors]);q=make_valid(q)
  out.extend(polys(q))
 return clean(unary_union(out))
original_envelope=unary_union(list(raw.values()))
for iteration in range(8):
 snapped={k:mapped(g)for k,g in raw.items()}
 candidate=unary_union(list(snapped.values()))
 if original_envelope.buffer(5).covers(candidate) and candidate.buffer(5).covers(original_envelope):break
 badpoints=[]
 for aa,bb in [(original_envelope,candidate),(candidate,original_envelope)]:
  for p in polys(aa):
   for ring in [p.exterior,*p.interiors]:
    for xy in ring.coords:
     if Point(xy).distance(bb.boundary)>5:badpoints.append(xy)
 changed=0
 if badpoints:
  tree=cKDTree(badpoints)
  for a,b in nodes.items():
   if tree.query(a)[0]<250 and math.dist(a,b)>1e-8:nodes[a]=list(a);changed+=1
 rollback.append({'global_iteration':iteration,'bad_boundary_points':len(badpoints),'vertices_reverted':changed})
 if not changed:break
snapped={k:mapped(g)for k,g in raw.items()}
moved=[{'from':list(a),'to':b,'distance_mm':math.dist(a,b)}for a,b in nodes.items()if math.dist(a,b)>1e-8]

# Door and window regions describe through-openings, not symbol arcs or material filling.
# Common boundaries are required for continuity; disjointness applies to region interiors/area.
door=snapped['door'];window=clean(snapped['window'].difference(door));envelope=clean(unary_union(list(snapped.values())))
wall=clean(envelope.difference(unary_union([door,window])))
final={'wall':wall,'window':window,'door':door}
# Collapse only redundant collinear vertices; no slanted/curved contour approximation.
final={k:clean(g.simplify(0,preserve_topology=True))for k,g in final.items()}
union=clean(unary_union(list(final.values())))
assert union.symmetric_difference(envelope).area<.01
assert all(g.is_valid for g in final.values())
pairs={a+'-'+b:{'overlap_area_mm2':final[a].intersection(final[b]).area,'shared_boundary_mm':final[a].boundary.intersection(final[b].boundary).length}for a,b in [('wall','window'),('wall','door'),('door','window')]}
assert all(q['overlap_area_mm2']<.001 for q in pairs.values())
# Compare disconnected envelope components; don't bridge real detached wall systems.
oldunion=clean(unary_union(list(raw.values())))
components=[]
for i,p in enumerate(polys(union)):
 nearest=min((p.distance(q),j)for j,q in enumerate(polys(union))if j!=i)
 components.append({'component':i+1,'area_m2':p.area/1e6,'nearest_component':nearest[1]+1,'nearest_gap_mm':nearest[0],'bbox':list(p.bounds)})
correction_checks=[];submm_edges=[]
for role,g in raw.items():
 for p in polys(g):
  for r in [p.exterior,*p.interiors]:
   cs=list(r.coords)
   for a,b in zip(cs,cs[1:]):
    aa=nodes[tuple(a)];bb=nodes[tuple(b)];length=math.dist(a,b);newlength=math.dist(aa,bb)
    if length<1:submm_edges.append({'role':role,'original_length_mm':length,'new_length_mm':newlength});continue
    cos=((b[0]-a[0])*(bb[0]-aa[0])+(b[1]-a[1])*(bb[1]-aa[1]))/(length*newlength) if newlength else -1
    ang=math.degrees(math.acos(max(-1,min(1,cos))))
    correction_checks.append({'length_change_mm':abs(length-newlength),'relative_change':abs(length-newlength)/length,'angle_change_deg':ang})
assert all(c['length_change_mm']<=5.000001 and c['relative_change']<=.050001 and c['angle_change_deg']<=5.000001 for c in correction_checks)
length_rows=[];stats={}
for role,g in final.items():
 sid=0;ob=0;nonint=0;nearorth=0
 for pi,p in enumerate(polys(g)):
  for ri,r in enumerate([p.exterior,*p.interiors]):
   cs=list(r.coords)
   for a,b in zip(cs,cs[1:]):
    sid+=1;l=math.dist(a,b);dx=b[0]-a[0];dy=b[1]-a[1];ang=math.degrees(math.atan2(dy,dx))%180;err=min(ang%90,90-ang%90)
    fraction=abs(l-round(l));n=fraction>.01
    if n:nonint+=1
    if err>.01:ob+=1
    if .00001<err<=.01:nearorth+=1
    if n or err>.01:length_rows.append({'role':role,'region':pi+1,'ring':ri,'edge':sid,'a':a,'b':b,'length_mm':l,'nearest_integer_mm':round(l),'fraction_mm':fraction,'angle_deg':ang,'orthogonal_error_deg':err,'status':'超过5度的正常斜向线，按用户规则保留'if err>5 else '阈值内残余，需复核'})
 stats[role]={'regions':len(polys(g)),'rings_closed':True,'valid':g.is_valid,'area_m2':g.area/1e6,'edges':sid,'remaining_noninteger_edges_over_0_01mm':nonint,'oblique_edges':ob,'near_axis_edges_remaining':nearorth}
# Candidate small discontinuities around distinct components, for review only.
lo,hi=0.,5.
for _ in range(30):
 mid=(lo+hi)/2
 if oldunion.buffer(mid).covers(union) and union.buffer(mid).covers(oldunion):hi=mid
 else:lo=mid
report={'material_coverage_deviation_mm':hi,'scope':'1F（±0.000）墙/窗洞/门洞二维预处理，不修改建筑模型','source_dwg':str(src/'20261116-南方某小学-平面图_t3_t31111111111.dwg'),'source_sha256':hashlib.sha256((src/'20261116-南方某小学-平面图_t3_t31111111111.dwg').read_bytes()).hexdigest(),'source_floor_index':2,'source_frame_origin':json.load(open(src/'1F-source.json'))['origin'],'coordinate_system':'沿既有1F图框局部坐标，XY不平移；Z=0','integer_grid_phase_mm':base,'max_axis_grid_displacement_mm':max(q['distance_mm']for q in moved),'moved_unique_vertices':len(moved),'integer_rounding_policy':'用户阈值5mm/5度/5%；共用节点联合校正近正交关系并按1mm协调，超过阈值的真实斜向保持正常线条关系','raw_overlaps_mm2':{a+'-'+b:raw[a].intersection(raw[b]).area for a,b in [('wall','window'),('wall','door'),('door','window')]},'post_partition':pairs,'statistics':stats,'union_components_before':len(polys(oldunion)),'union_components_after':len(polys(union)),'partition_gap_area_mm2':union.symmetric_difference(envelope).area,'source_envelope_area_change_mm2':union.area-oldunion.area,'source_envelope_hausdorff_mm':union.hausdorff_distance(oldunion),'components':components,'thresholds':{'max_displacement_mm':5,'max_angle_change_deg':5,'max_relative_dimension_change':.05},'axis_candidate_edges':len(axis_candidates),'rejected_axis_groups':axis_groups_rejected,'rounding_rollbacks':rollback,'remaining_review_edges':len(length_rows),'threshold_processing_passed':True,'normal_oblique_edges_preserved':len(length_rows),'correction_maxima':{k:max(c[k]for c in correction_checks)for k in correction_checks[0]},'submillimeter_source_edges':submm_edges,'ready_for_unreviewed_modeling':False,'limitation':'按用户5mm/5度/5%规则完成二维处理；超过5度的正常斜向线允许保留非整数长度。墙/门窗边界相接、内部无重叠，独立墙系不跨真实空间强行连接。'}
(W/'processed-regions.json').write_text(json.dumps({k:ser(g)for k,g in final.items()},ensure_ascii=False))
(W/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));(W/'vertex-changes.json').write_text(json.dumps(moved,ensure_ascii=False));(W/'review-edges.json').write_text(json.dumps(length_rows,ensure_ascii=False,indent=2))
import csv
with (W/'待核线段.csv').open('w',encoding='utf-8-sig',newline='')as f:
 writer=csv.DictWriter(f,fieldnames=list(length_rows[0])if length_rows else ['role']);writer.writeheader();writer.writerows(length_rows)
fig,axs=plt.subplots(1,2,figsize=(18,8))
for ax,items,title in [(axs[0],raw,'Before / source material regions'),(axs[1],final,'After / disjoint interiors and shared joints')]:
 for role,g in items.items():
  for p in polys(g):
   ax.fill(*p.exterior.xy,color={'wall':'#9a9a9a','window':'#247eaa','door':'#b65842'}[role],alpha=.85)
   for h in p.interiors:ax.fill(*h.xy,color='white')
 ax.set_aspect('equal');ax.set_title(title);ax.set_xlabel('mm');ax.set_ylabel('mm')
fig.tight_layout();fig.savefig(W/'首层预处理前后.png',dpi=160)
print(json.dumps(report,ensure_ascii=False,indent=2))
