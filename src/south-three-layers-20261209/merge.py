import Rhino,System,json,math,os,collections,hashlib,importlib.util
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-three-layers-20261209')
R=str(W)+'/'
P=json.load(open(R+'solid-plan.json'))
base=Path.home()/'Desktop/rhino建模文件/南方某小学/20261209-南方某小学-1212CAD-MCP重建-Rhino8.3dm'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='0d25a55968d082d67c427bec7e7ec2281ec10ca82a229491b6b7ccf444492a24'
f=Rhino.FileIO.File3dm.Read(str(base))
roles={'wall_solid':'AI建模::建-墙-砖','window_plane':'AI建模::建-窗','door_plane':'AI建模::建-门'}
old=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Teaching' and o.Attributes.GetUserString('AIFloor') in P and f.Layers[o.Attributes.LayerIndex].FullPath==roles.get(o.Attributes.GetUserString('AIRole'))]
removed=[str(o.Attributes.ObjectId) for o in old]
assert len(old)>2000
fail=json.loads((W/'fallback-report.json').read_text())
assert all('ids' in a for a in fail)
for o in old:assert f.Objects.Delete(o.Attributes.ObjectId)
layerpaths={l.FullPath:l.Index for l in f.Layers}
# Preserve the established component-only layer tree.
def target(role):
 stem={'wall_solid':'建-墙-砖','window_plane':'建-窗','door_plane':'建-门'}[role];hits=[l for l in f.Layers if l.FullPath=='AI建模::'+stem];assert len(hits)==1,(role,stem);return hits[0].Index
walls=[]
for part_path in ('wall-parts.3dm','wall-fallback.3dm'):
 parts=Rhino.FileIO.File3dm.Read(R+part_path)
 for o in parts.Objects:
  a=o.Attributes.Duplicate();a.LayerIndex=target('wall_solid');a.ObjectId=System.Guid.NewGuid()
  sid=f.Objects.AddBrep(o.Geometry.DuplicateBrep(),a);assert sid!=System.Guid.Empty;walls.append(str(sid))
blocks={};panels=[];adddef=next(m for m in f.InstanceDefinitions.GetType().GetMethods()if m.Name=='Add'and len(m.GetParameters())==5 and m.GetParameters()[3].ParameterType==System.Type.GetType('Rhino.Geometry.GeometryBase, RhinoCommon'))
def panel(role,fl,aa,bb,z,height,width_override=None,span=None,module=None):
 start=G.Point3d(aa[0],aa[1],z);end=G.Point3d(bb[0],bb[1],z);width=start.DistanceTo(end);nom=round(width,2);h=round(height,2);label='窗_600模数'if role=='window_plane'and abs(nom-600)<.01 else('窗_端部余量'if role=='window_plane'else'门_洞口');name='XF189三层线重建_'+label+'_W'+format(nom,'.2f').rstrip('0').rstrip('.')+'_H'+format(h,'.2f').rstrip('0').rstrip('.')
 if name not in blocks:
  geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,h)).ToBrep();da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=adddef.Invoke(f.InstanceDefinitions,System.Array[System.Object]([name,'南方某小学 UID189；实际尺寸毫米；600模数与精确余量分别命名',G.Point3d.Origin,geo,da]));assert idx>=0;blocks[name]=idx
 u=end-start;u.Unitize();xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=-u.Y;xf.M11=u.X;xf.M22=height/h;xf.M03=start.X;xf.M13=start.Y;xf.M23=start.Z;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=target(role);a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+name;a.WireDensity=-1
 for k,v in {'AIRun':'south-three-layers-20261209','AIRole':role,'AIFloor':fl,'BuildingZone':'Teaching','SourceCADMailUID':189,'BlockName':name,'Width':width,'Height':height,'BlockHeight':height,'BlockStart':json.dumps([start.X,start.Y,start.Z]),'BlockEnd':json.dumps([end.X,end.Y,end.Z]),'FloorBase':P[fl]['z'],'FloorHeight':P[fl]['height'],'OpeningSpan':span,'ModuleIndex':module,'WindowBottom':z if role=='window_plane'else'','WindowTop':z+height if role=='window_plane'else'','BeamDepthFromUpperFloor':830 if role=='window_plane'else'','DoorThreshold':0 if role=='door_plane'else''}.items():a.SetUserString(k,str(v))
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
# The dormitory standard-floor material is reconstructed from the current three
# CAD layers. Its accepted slab/drop contact remains the height datum.
spec=importlib.util.spec_from_file_location('solid',str(Path.home()/'.codex/skills/rhino-planar-solids/scripts/planar_solids.py'))
solid=importlib.util.module_from_spec(spec);spec.loader.exec_module(solid)
T=.01
def volume(b):return abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)
def curve(ps,z):return G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps])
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
dp=json.loads((W.parent/'south-mcp-production-20261209/dorm-coordinated-plan.json').read_text())
direct=json.loads((W.parent/'south-mcp-production-20261209/dorm-plan.json').read_text())
win=[]
for q in direct['windows']:
 if any(math.dist(q['a'],j['a'])<1 and math.dist(q['b'],j['b'])<1 for j in win):continue
 win.append(q)
assert len(win)==2
dormroles={'wall_solid':'墙体','door_solid':'门','window_simple':'窗'}
dormold=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Dormitory' and
 f.Layers[o.Attributes.LayerIndex].FullPath=='AI建模::宿舍::'+dormroles.get(o.Attributes.GetUserString('AIRole'),'') and o.Attributes.GetUserString('AIFloor') in dp['walls']]
templates={(o.Attributes.GetUserString('AIFloor'),o.Attributes.GetUserString('AIRole')):o.Attributes.Duplicate() for o in dormold}
dormids=[]
def adddorm(b,fl,role,n,source=''):
 assert b.IsValid and b.IsSolid
 a=templates[(fl,role)].Duplicate()
 a.ObjectId=System.Guid.NewGuid();a.Name=f'{fl}-{n}'
 a.SetUserString('AIRun','south-three-layers-20261209')
 a.SetUserString('SourceCADMailUID','189')
 if source:a.SetUserString('SourceCADPath','/'.join(source))
 oid=f.Objects.AddBrep(b,a);assert oid!=System.Guid.Empty
 dormids.append(dict(id=str(oid),floor=fl,role=role))
def leaf(a,b,z,thickness,height,u0=0,u1=1,offset=0):
 dx,dy=b[0]-a[0],b[1]-a[1];ll=math.hypot(dx,dy)
 nx,ny=-dy/ll,dx/ll
 ps=[(a[0]+dx*u+nx*h,a[1]+dy*u+ny*h) for u,h in [(u0,offset-thickness/2),(u1,offset-thickness/2),(u1,offset+thickness/2),(u0,offset+thickness/2)]]
 c=curve(ps+[ps[0]],z)
 return G.Extrusion.Create(c,height,True).ToBrep()
for fl,row in dp['walls'].items():
 z=row['z']
 adddorm(shell(row),fl,'wall_solid','宿舍墙-CAD原位重建')
 for q in win:
  adddorm(leaf(q['a'],q['b'],z+1200,18,1200,.002,.998),fl,'window_simple','宿舍楼梯间窗',q['source'])
 for q in dp['doors']:
  kind=q['kind']
  if kind=='推拉门':
   for low,hi,side in [(.006,.513,-18),(.487,.994,18)]:
    adddorm(leaf(q['a'],q['b'],z+10,30,2170,low,hi,side),fl,'door_solid',kind,q['source'])
  else:adddorm(leaf(q['a'],q['b'],z+12,25,2170,.01,.99),fl,'door_solid',kind,q['source'])
for o in dormold:
 oid=o.Attributes.ObjectId
 assert f.Objects.Delete(oid)
 removed.append(str(oid))
path=W/'wall-door-window-v8.3dm'
assert not path.exists() and f.Write(str(path),8)
counts=dict(collections.Counter(p['role'] for p in panels))
q=dict(path=str(path),removed_ids=removed,walls=walls,panels=panels,dorm=dormids,counts=counts)
(W/'merge-report.json').write_text(json.dumps(q,ensure_ascii=False,indent=2))
print(json.dumps({'walls':len(walls),'panels':counts,'dorm':dict(collections.Counter(a['role'] for a in dormids))},ensure_ascii=False))
