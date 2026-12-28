import math,json,collections,hashlib
from pathlib import Path
import rhino3dm as R
from shapely import set_precision,make_valid
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize,unary_union
W=Path.cwd(); A=W.parent/'south-cad-20261208'
audit=json.loads((A/'slab-qa.json').read_text())
base=A/'slab-review-v8.3dm'
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(base)==audit['sha256']
D=R.File3dm.Read(str(base)); C=R.File3dm.Read(str(A/'cad-native.3dm'))
V=json.loads((A/'vectors.json').read_text())
frames={x['floor']:x['origin'] for x in json.loads((A/'frames.json').read_text()) if x['role']=='sports'}
objs={str(o.Attributes.Id):o for o in C.Objects}
def points(c):
 ps=c.TryGetPolyline()
 if ps:return [(p.X,p.Y) for p in ps]
 if isinstance(c,R.PolyCurve):
  out=[]
  for i in range(c.SegmentCount):
   pp=points(c.SegmentCurve(i))
   if out and math.dist(out[-1],pp[0])<.01:pp=pp[1:]
   out.extend(pp)
  return out
 b=c.GetBoundingBox()
 n=max(16,min(2048,math.ceil(math.hypot(b.Max.X-b.Min.X,b.Max.Y-b.Min.Y)/45)))
 d=c.Domain
 return [(p.X,p.Y) for p in (c.PointAt(d.T0+(d.T1-d.T0)*i/n) for i in range(n+1))]
def parts(g):
 if g.geom_type=='Polygon':
  if not g.is_empty:yield g
 elif hasattr(g,'geoms'):
  for p in g.geoms:yield from parts(p)
def alllines(g):
 if g.geom_type=='LineString':
  if not g.is_empty:yield g
 elif hasattr(g,'geoms'):
  for p in g.geoms:yield from alllines(p)
def grid(g):return set_precision(g,.05)
def vector(fl,i):
 row=V['sports-'+fl][i]
 ox,oy=frames[fl]
 x=R.Transform.Identity()
 for b in row['path']:x=R.Transform.Multiply(x,objs[b].Geometry.Xform)
 c=objs[row['id']].Geometry.Duplicate()
 c.Transform(x)
 return grid(LineString([(a-ox,b-oy) for a,b in points(c)]))
def shape(fl,i):
 p=Polygon(vector(fl,i).coords)
 return grid(unary_union(list(parts(make_valid(p)))))
support=collections.defaultdict(list)
for o in D.Objects:
 a=o.Attributes;g=o.Geometry
 if a.LayerIndex not in {6,57,58,59,60,61,62,63,64}:continue
 if a.LayerIndex!=6 and a.GetUserString('AIRole')!='sports_slab_region':continue
 if not isinstance(g,R.Brep):continue
 for face in g.Faces:
  b=face.DuplicateFace(False);bb=b.GetBoundingBox()
  zz=[q.Location.Z for q in b.Vertices];z=round((min(zz)+max(zz))/2,3)
  if abs(max(zz)-min(zz))>.02 or min(abs(z-q) for q in [-4500,-4485,5400,5415])>.02:continue
  edges=unary_union([grid(LineString(points(e))) for e in b.Edges])
  loops=list(polygonize(edges))
  # polygonize returns holes as separate cells. Keep cells with original outer-minus-inner parity.
  if loops:
   rings={Polygon(p.exterior).normalize().wkb:Polygon(p.exterior) for p in loops}
   shell=[p for p in loops if sum(q.covers(p.representative_point()) for q in rings.values())%2==1]
   support[z].extend(shell)
for k,v in support.items():print('support',k,round(unary_union(v).area/1e6,3))
assert set(support)=={-4500,5400}
area={z:grid(unary_union(p)) for z,p in support.items()}
def section(fl):return [-4500.] if fl=="GF" else [5400.]
def district(fl):return grid(unary_union([area[z] for z in section(fl)]))
# IDs below are the CAD vector indices in the two labelled frames. The area
# around the two badminton courts and the painted boundary are separate CAD rings.
jobs={
 'GF':[(124,57,'篮球场北'),(126,58,'篮球场南')],
 '2F':[(0,59,'主席台'),(180,61,'篮球场'),(168,62,'足球场'),(146,63,'沙坑'),(178,64,'羽毛球场'),(148,60,'直道旁场地')]
}
colors={57:(159,85,67,255),58:(159,85,67,255),59:(151,152,159,255),60:(91,137,76,255),61:(159,85,67,255),
        62:(91,137,76,255),63:(211,182,129,255),64:(65,128,127,255),9:(165,67,50,255),10:(70,130,85,255),
        11:(245,245,240,255),76:(245,245,240,255),77:(245,245,240,255)}
new=[];old=[];qa={};overlays={}
def solid(p,z,h):
 def loop(ring):
  return R.PolylineCurve([R.Point3d(x,y,0) for x,y in ring.coords])
 ext=R.Extrusion()
 assert ext.SetPathAndUp(R.Point3d(0,0,z),R.Point3d(0,0,z+h),R.Vector3d(0,1,0))
 from shapely.geometry.polygon import orient
 p=orient(p)
 assert ext.SetOuterProfile(loop(p.exterior),True)
 for hole in p.interiors:
  assert ext.AddInnerProfile(loop(hole))
 assert ext.IsSolid and ext.IsValid
 return ext
def emit(g,fl,li,label,role,dz,h):
 result=[]
 for z in section(fl):
  valid=grid(g.intersection(area[z]))
  for k,p in enumerate(parts(valid)):
   if p.area<10:continue
   attrs=R.ObjectAttributes();attrs.Name=f'{fl}-{label}-{z:.0f}-{k+1}';attrs.LayerIndex=li
   attrs.ColorSource=R.ObjectColorSource.ColorFromObject;attrs.ObjectColor=colors[li]
   attrs.SetUserString('AIRole',role);attrs.SetUserString('SourceCAD','1212121.dwg')
   attrs.SetUserString('SportsFloor',fl)
   geom=solid(p,z+dz,h)
   key=str(D.Objects.Add(geom,attrs));new.append(key);result.append((key,p))
 return result
for o in list(D.Objects):
 a=o.Attributes
 if a.LayerIndex in {9,10,11,76,77} or a.GetUserString('AIRole')=='sports_finish_region' and a.LayerIndex in set(range(59,65)):
  old.append(str(a.Id));D.Objects.Delete(a.Id)
# Existing partitioned load-bearing slabs keep their dimensions and GUIDs.
# Neutralize their former field colors so superseded layouts do not show beside new finishes.
modified=[]
for o in D.Objects:
 a=o.Attributes
 if a.LayerIndex in set(range(57,65)) and a.GetUserString('AIRole')=='sports_slab_region':
  a.ColorSource=R.ObjectColorSource.ColorFromObject
  a.ObjectColor=D.Layers[6].Color
  modified.append(str(a.Id))
  assert D.Objects.FindId(a.Id).Attributes.ObjectColor==D.Layers[6].Color
for fl,rows in jobs.items():
 lines={i:vector(fl,i) for i,x in enumerate(V['sports-'+fl]) if x['layer'].startswith('Z-SITE-SPRT')}
 frame=grid(district(fl))
 finish=[];occupied=Polygon()
 for i,li,label in rows:
  expected=shape(fl,i)
  actual=grid(expected.difference(occupied))
  clipped=actual.intersection(frame)
  assert clipped.area/actual.area>.95,(fl,label,actual.area,clipped.area)
  finish.extend(emit(actual,fl,li,label,'sports_finish_20261209',0,1))
  occupied=grid(unary_union([occupied,actual]))
 if fl=='2F':
  inner,outer=shape(fl,162),shape(fl,166)
  a,b=lines[150],lines[158]
  straight=grid(Polygon([a.coords[0],a.coords[-1],b.coords[-1],b.coords[0]]))
  track=grid(unary_union([outer.difference(inner),straight]).difference(occupied))
  emit(track,fl,9,'环形跑道及直道','sports_finish_20261209',0,1)
  grass=grid(inner.difference(unary_union([occupied,straight])))
  emit(grass,fl,10,'场地草坪','sports_finish_20261209',0,1)
  lane_indices=set(range(149,167))&lines.keys()
  boundary_indices={0,146,147,148,168,178,180}
 else:
  lane_indices=set();boundary_indices=set()
 # Color material boundaries are drawn by the finishes. Only sports marking lines are painted.
 mark_lines={i:l for i,l in lines.items() if i not in boundary_indices|lane_indices}
 marks=grid(unary_union(list(mark_lines.values())))
 # Resolve narrow polygons from paired lines before widening remaining single lines to 50mm.
 pairs=grid(unary_union([p for p in polygonize(marks) if p.area>400 and p.buffer(-55).is_empty]))
 remaining=marks.difference(pairs.buffer(.5))
 paint=grid(unary_union([pairs,remaining.buffer(25,cap_style='flat',join_style='mitre',mitre_limit=2)]))
 built=emit(paint,fl,76 if fl=='GF' else 77,'双线标线','sports_marking_20261209',1,1)
 lanes=[]
 if lane_indices:
  lane=grid(unary_union([lines[i] for i in lane_indices]))
  lanes=emit(grid(lane.buffer(25,cap_style='flat',join_style='mitre')),fl,11,'跑道分道线','sports_lane_20261209',1,1)
 cov=unary_union([p for _,p in built+lanes]).buffer(1)
 full_source=unary_union(list(mark_lines.values())+[lines[i] for i in lane_indices])
 source=full_source.intersection(frame)
 overlays[fl]=dict(tolerance_mm=1,source=[dict(id=f'{fl}-{i}',role='line',points=list(p.coords))
     for i,p in enumerate(alllines(source))],outside_support_mm=full_source.difference(frame).length)
 missing=source.difference(cov).length
 assert missing<max(1000,source.length*.015),(fl,missing,source.length)
 qa[fl]=dict(sections=len(finish),marking_parts=len(built),lane_parts=len(lanes),source_mm=source.length,missing_mm=missing)
print('QA',qa)
(W/'line-reference.json').write_text(json.dumps(overlays))
out=W/'sports-readback.3dm'
assert not out.exists() and D.Write(str(out),8)
(W/'build.json').write_text(json.dumps(dict(baseline_sha256=sha(base),output_sha256=sha(out),added=new,removed=old,recolored=modified,qa=qa),ensure_ascii=False,indent=2))
