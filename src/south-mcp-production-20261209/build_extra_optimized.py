from pathlib import Path
import Rhino,System,json,collections,traceback,importlib.util,math
G=Rhino.Geometry
w=Path('.//artifacts/south-mcp-production-20261209')
f=Rhino.FileIO.File3dm.Read(str(w/'teaching-stage-v8.3dm'))
cad=Rhino.FileIO.File3dm.Read(str(w/'cad-native.3dm'))
P=json.loads((w/'dorm-coordinated-plan.json').read_text())
v=json.loads((w/'vectors.json').read_text())
frames=json.loads((w/'frames.json').read_text())
base_rows=json.loads((w.parent/'south-cad-20261208/base-slabs.json').read_text())
J={'new':[],'removed':[],'failed':[]}
T=.01
spec=importlib.util.spec_from_file_location('solid',str(Path.home()/'.codex/skills/rhino-planar-solids/scripts/planar_solids.py'))
solid=importlib.util.module_from_spec(spec);spec.loader.exec_module(solid)
exec(compile((w/'prismatic_stair.py').read_text(),'prismatic_stair.py','exec'))
def record_failure(category,key,e):
 J['failed'].append(dict(category=category,key=key,error=str(e) or traceback.format_exc().splitlines()[-2]))
def volume(b):return abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)
def add(g,a,category):
 assert g and g.IsValid,category
 assert f.Layers[a.LayerIndex].FullPath.startswith('AI建模::')
 a=a.Duplicate();a.ObjectId=System.Guid.NewGuid()
 a.SetUserString('MCPRebuildRun','south-mcp-production-20261209')
 a.SetUserString('SourceCADMailUID','189')
 oid=f.Objects.Add(g,a);assert oid!=System.Guid.Empty
 J['new'].append(dict(id=str(oid),category=category,name=a.Name,layer=f.Layers[a.LayerIndex].FullPath))
 return oid
def remove(o):
 assert f.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::')
 oid=o.Attributes.ObjectId
 assert f.Objects.Delete(oid)
 J['removed'].append(str(oid))
def replace(o,g,category):
 sid=add(g,o.Attributes,category)
 remove(o)
 return sid
def curve(ps,z):return G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps])
def native(row,fl,z):
 c=cad.Objects.FindId(System.Guid(row['id'])).Geometry.DuplicateCurve()
 for parent in reversed(row['path']):assert c.Transform(cad.Objects.FindId(System.Guid(parent)).Geometry.Xform)
 frame=next(q for q in frames if q['floor']==fl and q['role']=='slab')
 ox,oy=frame['origin'];assert c.Transform(G.Transform.Translation(-ox,-oy,z-c.PointAtStart.Z))
 assert c.IsValid and c.IsClosed and c.IsPlanar(T)
 return c
def slab_from_loops(outer,inners,depth,check_volume=True):
 caps=G.Brep.CreatePlanarBreps(outer,T);assert caps and len(caps)==1
 face=caps[0]
 for hole in inners:assert face.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[hole]) is not None
 face.Compact()
 assert face.IsValid
 body=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,depth)),True)
 assert body and body.IsSolid and body.IsValid
 area=G.AreaMassProperties.Compute(face).Area
 if check_volume:assert abs(volume(body)-area*abs(depth))<max(10,area*abs(depth)*1e-6)
 if body.SolidOrientation==G.BrepSolidOrientation.Inward:body.Flip()
 return body
lookup=lambda s:f.Objects.FindId(System.Guid(s))
# Rebuild B1–6F CAD slabs with their previously classified genuine openings.
original=json.loads((w.parent/'south-cad-20261208/slab-plan.json').read_text())
built=json.loads((w.parent/'south-cad-20261208/slab-build.json').read_text())
for plan,recipe in zip(original,built):
 for i,(outline,sid) in enumerate(zip(plan['parts'],recipe['new'])):
  try:
   o=lookup(sid);z=plan['z']
   if plan['floor']=='2F' and outline['area']<100000:
    remove(o);continue
   g=slab_from_loops(curve(outline['outer'],z),[curve(h,z) for h in outline['holes']],-150)
   replace(o,g,'教学楼板')
  except Exception as e:record_failure('教学楼板',sid,e)
(w/'extra-progress.txt').write_text('# GF court cutouts')
# GF court cutouts: northern outline addition matches CAD court; southern ring equals the partitioned court.
try:
 row=next(q for q in base_rows if q['name']=='GF-low-120mm楼板-0')
 old=lookup(row['id']);z=-4500
 holes=[curve(h['xy'],z) for h in row['faces'][0] if h['type']=='Inner' and G.AreaMassProperties.Compute(curve(h['xy'],z)).Area<600000000]
 assert len(holes)==5
 g=slab_from_loops(native(v['slab-GF'][0],'GF',z),holes,-150)
 a=old.Attributes.Duplicate();a.Name='GF-运动场承托楼板-150';a.SetUserString('AIRole','slab_solid_150');a.SetUserString('Thickness','150')
 add(g,a,'GF运动场承托板')
 for sid in (row['id'],'fc2ae712-f116-41cc-943b-1144fef99164','e1f2995b-5898-447c-91ac-f9b44efc8c84'):remove(lookup(sid))
except Exception as e:record_failure('GF运动场承托板','GF',e)
try:
 z=23500
 g=slab_from_loops(native(v['slab-RF'][1],'RF',z),[native(v['slab-RF'][0],'RF',z)],-150)
 old=lookup('b888c18d-b442-4a17-8725-9c4f3b2bce36');a=old.Attributes.Duplicate()
 a.Name='RF-教学区楼板150';a.SetUserString('AIRole','slab_solid_150');a.SetUserString('Thickness','150')
 add(g,a,'教学屋面板')
 for sid in ['b888c18d-b442-4a17-8725-9c4f3b2bce36','ab17bcce-abf4-4915-81de-2b64b7a5ffae']:remove(lookup(sid))
except Exception as e:record_failure('教学屋面板','RF',e)
(w/'extra-progress.txt').write_text('def shell(row):')
def shell(row):
 stage=row['stage'];fs=[]
 for lv in stage['levels']:
  for p in lv['polygons']:
   for ring in [p['outer'],*p['holes']]:
    c=curve(ring,lv['z0'])
    for e in c.DuplicateSegments():
     if e.GetLength()>1e-7:fs.append(G.Surface.CreateExtrusion(e,G.Vector3d(0,0,lv['z1']-lv['z0'])).ToBrep())
 for cap in stage['caps']:
  for p in cap['polygons']:fs.append(solid.create_planar_cap(p,cap['z'],T)[0])
 bs=G.Brep.JoinBreps(fs,T)
 assert bs and len(bs)==1 and bs[0].IsSolid and bs[0].IsValid,'continuous shell join failed'
 g=bs[0];g.MergeCoplanarFaces(T)
 if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 assert g.Transform(G.Transform.Translation(*row['origin'],row['z']))
 assert abs(volume(g)-stage['expected_volume'])<max(10,stage['expected_volume']*1e-6)
 return g
(w/'extra-progress.txt').write_text('dorm=[')
dorm=[o for o in f.Objects if f.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::宿舍::')]
for o in dorm:
 a=o.Attributes;fl=a.GetUserString('AIFloor');r=a.GetUserString('AIRole')
 try:
  if r=='wall_solid':
   replace(o,shell(P['walls'][fl]),'宿舍墙')
  elif r=='dorm_slab_150':
   if fl=='RF':
    p=P['roof'][0];g=slab_from_loops(curve(p['outer'],23000),[curve(h,23000) for h in p['holes']],-150)
   else:g=shell(P['drop']['levels'][fl])
   replace(o,g,'宿舍楼板')
  elif r in ('furniture','door_solid','window_simple','dorm_ac_block'):
   # Keep furniture and opening detailing where source geometry matches the standard floor;
   # copy each verified geometric prototype as a fresh file object, preserving the AC definition.
   replace(o,o.Geometry.Duplicate(),'宿舍家具及门窗')
 except Exception as e:record_failure('宿舍',a.Name,e)
for row in P['audit']['new_doors']:
 for fl,stage in P['walls'].items():
  try:
   p0,p1=row['a'],row['b'];dx,dy=p1[0]-p0[0],p1[1]-p0[1];length=math.hypot(dx,dy)
   ux,uy=dx/length,dy/length;nx,ny=-uy,ux
   z=stage['z'];xx,yy=p0
   outline=[(xx+20*ux-15*nx,yy+20*uy-15*ny),(p1[0]-20*ux-15*nx,p1[1]-20*uy-15*ny),(p1[0]-20*ux+15*nx,p1[1]-20*uy+15*ny),(xx+20*ux+15*nx,yy+20*uy+15*ny)]
   g=slab_from_loops(curve(outline+[outline[0]],z+10),[],2170)
   template=next(o for o in f.Objects if o.Attributes.GetUserString('AIRole')=='door_solid' and o.Attributes.GetUserString('AIFloor')==fl and f.Layers[o.Attributes.LayerIndex].FullPath=='AI建模::宿舍::门')
   a=template.Attributes.Duplicate();a.Name=fl+'-宿舍新增CAD平开门';add(g,a,'宿舍新增门')
  except Exception as e:record_failure('宿舍新增门',fl,e)
(w/'extra-progress.txt').write_text('# Re-extrude')
# Re-extrude the CAD-verified selected sports finish profiles at their authored heights.
for o in list(f.Objects):
 a=o.Attributes;r=a.GetUserString('AIRole') or ''
 if r not in ('sports_finish_20261209','sports_marking_20261209','sports_lane_20261209'):continue
 try:
  g=o.Geometry
  assert isinstance(g,G.Extrusion)
  z=g.PathStart.Z;dz=g.PathEnd.Z-z
  loops=[g.Profile3d(i,0) for i in range(g.ProfileCount)]
  if len(loops)>8 or sum(loop.SpanCount for loop in loops)>90:
   k=g.Duplicate()
  else:k=slab_from_loops(loops[0],loops[1:],dz,False)
  replace(o,k,'运动场面层及双线')
 except Exception as e:record_failure('运动场面层及双线',a.Name,e)
(w/'extra-progress.txt').write_text('report=json.loads')
report=json.loads((w/'stair-match.json').read_text())
for p in report['matched']:
 o=lookup(p['id'])
 try:
  g=o.Geometry
  if isinstance(g,G.Extrusion):g=g.ToBrep()
  if p['layer']=='AI建模::建-楼梯' and p['family']=='stairs':
   h,qa=reconstruct(g)
   replace(o,h,'已配准疏散楼梯')
  else:
   # Reassemble actual trimmed faces to preserve the open underside and exact analytic arcs.
   faces=[face.DuplicateFace(False) for face in g.Faces]
   join=list(G.Brep.JoinBreps(faces,T) or [])
   assert join and all(k.IsValid for k in join)
   area0=G.AreaMassProperties.Compute(g).Area
   assert abs(area0-sum(G.AreaMassProperties.Compute(b).Area for b in join))<max(1,area0*1e-7)
   for b in join:add(b,o.Attributes,'已配准景观台阶')
   remove(o)
 except Exception as e:record_failure('楼梯台阶',p['name'],e)
(w/'extra-progress.txt').write_text('out=w/')
out=w/'production-optimized-v8.3dm'
assert not out.exists() and f.Write(str(out),8)
(w/'extra-optimized-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2))
print(json.dumps(dict(path=str(out),counts=collections.Counter(x['category'] for x in J['new']),failed=collections.Counter(x['category'] for x in J['failed'])),ensure_ascii=False))
