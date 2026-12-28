import Rhino,System,json,math,os,collections,hashlib
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-cad-20261208')
R=str(Path('.//artifacts/south-mcp-1212-rebuild'))+'/'
P=json.load(open(R+'solid-plan.json'))
base=W.parent/'south-sports-20261209/sports-readback.3dm'
with base.open('rb') as h: assert hashlib.file_digest(h,'sha256').hexdigest()=='8f152a17090478d1bf0e887f3cd859d67ca84e284661ba2e42a3895a1a194c2f'
f=Rhino.FileIO.File3dm.Read(str(base))
roles={'wall_solid':'AI建模::建-墙-砖','window_plane':'AI建模::建-窗','door_plane':'AI建模::建-门'}
old=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Teaching' and o.Attributes.GetUserString('AIFloor') in P and f.Layers[o.Attributes.LayerIndex].FullPath==roles.get(o.Attributes.GetUserString('AIRole'))]
removed=[str(o.Attributes.ObjectId) for o in old]
assert len(old)==2674 or len(old)>2000
for o in old: assert f.Objects.Delete(o.Attributes.ObjectId)
layerpaths={l.FullPath:l.Index for l in f.Layers}
# Preserve the established component-only layer tree.
def target(role):
 stem={'wall_solid':'建-墙-砖','window_plane':'建-窗','door_plane':'建-门'}[role];hits=[l for l in f.Layers if l.FullPath=='AI建模::'+stem];assert len(hits)==1,(role,stem);return hits[0].Index
walls=[]
for part_path in ('wall-parts.3dm','wall-fallback.3dm','wall-repair.3dm'):
 parts=Rhino.FileIO.File3dm.Read(R+part_path)
 for o in parts.Objects:
  a=o.Attributes.Duplicate();a.LayerIndex=target('wall_solid');a.ObjectId=System.Guid.NewGuid()
  sid=f.Objects.AddBrep(o.Geometry.DuplicateBrep(),a);assert sid!=System.Guid.Empty;walls.append(str(sid))
blocks={};panels=[];adddef=next(m for m in f.InstanceDefinitions.GetType().GetMethods()if m.Name=='Add'and len(m.GetParameters())==5 and m.GetParameters()[3].ParameterType==System.Type.GetType('Rhino.Geometry.GeometryBase, RhinoCommon'))
def panel(role,fl,aa,bb,z,height,width_override=None,span=None,module=None):
 start=G.Point3d(aa[0],aa[1],z);end=G.Point3d(bb[0],bb[1],z);width=start.DistanceTo(end);nom=round(width,2);h=round(height,2);label='窗_600模数'if role=='window_plane'and abs(nom-600)<.01 else('窗_端部余量'if role=='window_plane'else'门_洞口');name='XF189重建_'+label+'_W'+format(nom,'.2f').rstrip('0').rstrip('.')+'_H'+format(h,'.2f').rstrip('0').rstrip('.')
 if name not in blocks:
  geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,h)).ToBrep();da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=adddef.Invoke(f.InstanceDefinitions,System.Array[System.Object]([name,'南方某小学 UID189；实际尺寸毫米；600模数与精确余量分别命名',G.Point3d.Origin,geo,da]));assert idx>=0;blocks[name]=idx
 u=end-start;u.Unitize();xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=-u.Y;xf.M11=u.X;xf.M22=height/h;xf.M03=start.X;xf.M13=start.Y;xf.M23=start.Z;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=target(role);a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+name;a.WireDensity=-1
 for k,v in {'AIRun':'south-door-head-20261209','AIRole':role,'AIFloor':fl,'BuildingZone':'Teaching','SourceCADMailUID':189,'BlockName':name,'Width':width,'Height':height,'BlockHeight':height,'BlockStart':json.dumps([start.X,start.Y,start.Z]),'BlockEnd':json.dumps([end.X,end.Y,end.Z]),'FloorBase':P[fl]['z'],'FloorHeight':P[fl]['height'],'OpeningSpan':span,'ModuleIndex':module,'WindowBottom':z if role=='window_plane'else'','WindowTop':z+height if role=='window_plane'else'','BeamDepthFromUpperFloor':830 if role=='window_plane'else'','DoorThreshold':0 if role=='door_plane'else''}.items():a.SetUserString(k,str(v))
 sid=f.Objects.AddInstanceObject(blocks[name],xf,a);assert sid!=System.Guid.Empty;panels.append({'id':str(sid),'floor':fl,'role':role,'width':width,'height':height,'bottom':z,'top':z+height,'name':name,'span':span,'module':module,'points':[[start.X,start.Y,start.Z],[end.X,end.Y,end.Z]]})
for fl,p in P.items():
 for si,axis in enumerate(p['window_axes']):
  aa,bb=axis;dx,dy=bb[0]-aa[0],bb[1]-aa[1];length=math.hypot(dx,dy);n=int((length+.005)//600);cuts=[min(i*600,length)for i in range(n+1)]
  if length-cuts[-1]>.01:cuts.append(length)
  else:cuts[-1]=length
  if len(cuts)<2:cuts=[0,length]
  for mi,(a,b)in enumerate(zip(cuts,cuts[1:])):
   pa=[aa[0]+dx*a/length,aa[1]+dy*a/length];pb=[aa[0]+dx*b/length,aa[1]+dy*b/length];panel('window_plane',fl,pa,pb,p['window_sill'],p['window_head']-p['window_sill'],span=si,module=mi)
 for si,(aa,bb)in enumerate(p['doors']):panel('door_plane',fl,aa,bb,p['z'],2200,span=si)
cad=Rhino.FileIO.File3dm.Read(str(W/'cad-native.3dm'))
data=json.loads((W/'vectors.json').read_text())['slab-2F'][3]
source=cad.Objects.FindId(System.Guid(data['id'])).Geometry.DuplicateCurve()
for parent in reversed(data['path']):
 assert source.Transform(cad.Objects.FindId(System.Guid(parent)).Geometry.Xform)
origin=next(q['origin'] for q in json.loads((W/'frames.json').read_text()) if q['role']=='slab' and q['floor']=='2F')
z=5400.
assert source.Transform(G.Transform.Translation(-origin[0],-origin[1],z-source.PointAtStart.Z))
assert source.IsClosed and source.IsPlanar(.001) and source.IsValid
shell=G.Brep.CreatePlanarBreps(source,.001)
assert shell and len(shell)==1 and shell[0].Loops.Count==1
slab=shell[0].Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,-150)),True)
assert slab and slab.IsValid and slab.IsSolid
if slab.SolidOrientation==G.BrepSolidOrientation.Inward:slab.Flip()
bb=slab.GetBoundingBox(True)
assert abs(bb.Min.Z-5250)<.001 and abs(bb.Max.Z-5400)<.001
area=G.AreaMassProperties.Compute(shell[0]).Area
vol=G.VolumeMassProperties.Compute(slab).Volume
assert abs(vol-area*150)<vol*1e-6
old_ids=['8c23fe4e-36cf-4ee0-b518-b1085121bf35','4feadceb-9d97-4fe3-a077-442253006065','29708ada-031d-4054-9d97-6b6f2e06e67a','759250fc-be0a-43af-bf08-b0728f18c6a9','9cd20dc2-2bec-41ec-b04e-625df7701977','c65312d4-fd7e-4a14-b12b-4ceb2852c572','cba7830a-8114-42bc-9035-efb13a7268f9']
a=f.Objects.FindId(System.Guid(old_ids[0])).Attributes.Duplicate()
a.ObjectId=System.Guid.NewGuid();a.Name='2F-运动场承托楼板-150';a.RemoveFromAllGroups()
for k,v in dict(AIRun='south-door-head-20261209',AIRole='slab_solid_150',Thickness=150,SourceCADMailUID=189,SourceCurveID=data['id']).items():a.SetUserString(k,str(v))
for sid in old_ids:
 assert f.Layers[f.Objects.FindId(System.Guid(sid)).Attributes.LayerIndex].FullPath.startswith('AI建模::')
 assert f.Objects.Delete(System.Guid(sid))
new_slab=str(f.Objects.AddBrep(slab,a))
assert new_slab!=str(System.Guid.Empty)
path=R+'coordinated-review-v8.3dm'
assert not os.path.exists(path) and f.Write(path,8)
counts=dict(collections.Counter(p['role'] for p in panels))
J=dict(path=path,removed_ids=removed+old_ids,walls=walls,panels=panels,slab=dict(id=new_slab,area=area,volume=vol,source=data['id']),counts=counts)
Path(R+'merge-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2))
result=dict(path=path,removed=len(removed)+len(old_ids),walls=len(walls),counts=counts,slab=J['slab'])
