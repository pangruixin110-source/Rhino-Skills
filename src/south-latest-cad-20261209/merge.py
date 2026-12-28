import Rhino,System,json,math,os,collections,hashlib,importlib.util
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-latest-cad-20261209')
R=str(W)+'/'
P=json.load(open(R+'solid-plan.json'))
base=Path.home()/'Desktop/rhino建模文件/南方某小学/20261209-南方某小学-按CAD三图层重建墙门窗-Rhino8.3dm'
assert hashlib.sha256(base.read_bytes()).hexdigest()=='90a7e7ecd0d5d1d68da70e289769ff05a5dd70de9f6276c0bad8c00ab9f9d61e'
f=Rhino.FileIO.File3dm.Read(str(base))
roles={'wall_solid':'AI建模::建-墙-砖','window_plane':'AI建模::建-窗','door_plane':'AI建模::建-门'}
diff=json.load(open(R+'component-diff.json'))
targets=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Teaching' and o.Attributes.GetUserString('AIFloor') in P and f.Layers[o.Attributes.LayerIndex].FullPath==roles.get(o.Attributes.GetUserString('AIRole'))]
removed=[]
def remove(o):
 oid=o.Attributes.ObjectId
 assert f.Objects.Delete(oid)
 removed.append(str(oid))
def pan_key(role,fl,a,b,h):
 return role,fl,tuple(sorted(tuple(round(v,2) for v in p) for p in (a,b))),round(h,2)
old_panels=collections.defaultdict(list)
retained_panels=set()
retained_walls=[]
for o in targets:
 a=o.Attributes
 role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor')
 if role=='wall_solid':
  if int(a.GetUserString('WallComponent')) in diff[fl]['old_remove']:remove(o)
  else:retained_walls.append(str(a.ObjectId))
 else:
  old_panels[pan_key(role,fl,json.loads(a.GetUserString('BlockStart')),json.loads(a.GetUserString('BlockEnd')),float(a.GetUserString('Height')))].append(o)
fail=json.loads((W/'fallback-report.json').read_text())
assert all('ids' in a for a in fail),[a for a in fail if 'ids' not in a]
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
 start=G.Point3d(aa[0],aa[1],z);end=G.Point3d(bb[0],bb[1],z);width=start.DistanceTo(end);nom=round(width,2);h=round(height,2);label='窗_600模数'if role=='window_plane'and abs(nom-600)<.01 else('窗_端部余量'if role=='window_plane'else'门_洞口');name='XF191定位_'+label+'_W'+format(nom,'.2f').rstrip('0').rstrip('.')+'_H'+format(h,'.2f').rstrip('0').rstrip('.')
 key=pan_key(role,fl,[start.X,start.Y,start.Z],[end.X,end.Y,end.Z],height)
 prior=old_panels.get(key)
 if prior:
  old=prior.pop()
  a=old.Attributes
  original_a=json.loads(a.GetUserString('BlockStart'))
  original_b=json.loads(a.GetUserString('BlockEnd'))
  oid=str(a.ObjectId)
  retained_panels.add(oid)
  panels.append({'id':oid,'floor':fl,'role':role,'width':width,'height':height,'bottom':z,'top':z+height,'name':a.Name,'span':span,'module':module,'points':[original_a,original_b],'retained':True})
  return
 if name not in blocks:
  geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,h)).ToBrep();da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=adddef.Invoke(f.InstanceDefinitions,System.Array[System.Object]([name,'南方某小学 UID191；实际尺寸毫米；600模数与精确余量分别命名',G.Point3d.Origin,geo,da]));assert idx>=0;blocks[name]=idx
 u=end-start;u.Unitize();xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=-u.Y;xf.M11=u.X;xf.M22=height/h;xf.M03=start.X;xf.M13=start.Y;xf.M23=start.Z;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=target(role);a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+name;a.WireDensity=-1
 for k,v in {'AIRun':'south-latest-cad-20261209','AIRole':role,'AIFloor':fl,'BuildingZone':'Teaching','SourceCADMailUID':191,'BlockName':name,'Width':width,'Height':height,'BlockHeight':height,'BlockStart':json.dumps([start.X,start.Y,start.Z]),'BlockEnd':json.dumps([end.X,end.Y,end.Z]),'FloorBase':P[fl]['z'],'FloorHeight':P[fl]['height'],'OpeningSpan':span,'ModuleIndex':module,'WindowBottom':z if role=='window_plane'else'','WindowTop':z+height if role=='window_plane'else'','BeamDepthFromUpperFloor':830 if role=='window_plane'else'','DoorThreshold':0 if role=='door_plane'else''}.items():a.SetUserString(k,str(v))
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
for oo in old_panels.values():
 for o in oo:remove(o)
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
 assert bs and all(g.IsValid and g.IsSolid for g in bs),'continuous shell join failed'
 for g in bs:
  g.MergeCoplanarFaces(T)
  if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
  assert g.Transform(G.Transform.Translation(*row['origin'],row['z']))
 assert abs(sum(volume(g) for g in bs)-stage['expected_volume'])<max(10,stage['expected_volume']*1e-6)
 return list(bs)
def dorm_banded(fl,row):
 plans=json.loads((W/'dorm-safe-profiles.json').read_text())[fl]
 result=[]
 for p in plans:
  last=None
  for option in p['options']:
   try:
    assert option
    built=[]
    for poly in option:
     cap=solid.create_planar_cap(poly,p['z'],.001)[0]
     g=cap.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,p['dz'])),True)
     assert g and g.IsValid and g.IsSolid
     if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
     assert g.Transform(G.Transform.Translation(*row['origin'],row['z']))
     built.append(g)
    assert abs(sum(volume(g) for g in built)-p['area']*p['dz'])<max(100, p['area']*p['dz']*.00004)
    result.extend(built)
    last=None
    break
   except Exception as e:last=e
  assert last is None,(fl,p['z'],p['area'],str(last))
 return result
dp=json.loads((W/'dorm-coordinated-plan.json').read_text())
dormroles={'wall_solid':'墙体','door_solid':'门','window_simple':'窗'}
dormold=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Dormitory' and
 f.Layers[o.Attributes.LayerIndex].FullPath=='AI建模::宿舍::'+dormroles.get(o.Attributes.GetUserString('AIRole'),'') and o.Attributes.GetUserString('AIFloor') in dp]
templates={(o.Attributes.GetUserString('AIFloor'),o.Attributes.GetUserString('AIRole')):o.Attributes.Duplicate() for o in dormold}
dormids=[]
dorm_keep=set()
def dorm_key(g,fl,role):
 bb=g.GetBoundingBox(True)
 return fl,role,tuple(round(v,2) for pt in (bb.Min,bb.Max) for v in (pt.X,pt.Y,pt.Z))
dorm_pool=collections.defaultdict(list)
for o in dormold:
 a=o.Attributes
 if a.GetUserString('AIRole')!='wall_solid':dorm_pool[dorm_key(o.Geometry,a.GetUserString('AIFloor'),a.GetUserString('AIRole'))].append(o)

def adddorm(b,fl,role,n,source=''):
 assert b.IsValid and b.IsSolid
 prev=dorm_pool.get(dorm_key(b,fl,role))
 if prev:
  o=prev.pop()
  if abs(volume(o.Geometry)-volume(b))<1:
   oid=str(o.Attributes.ObjectId)
   dorm_keep.add(oid)
   dormids.append(dict(id=oid,floor=fl,role=role,retained=True))
   return
 a=templates[(fl,role)].Duplicate()
 a.ObjectId=System.Guid.NewGuid();a.Name=f'{fl}-{n}'
 a.SetUserString('AIRun','south-latest-cad-20261209')
 a.SetUserString('SourceCADMailUID','191')
 if source:a.SetUserString('SourceCADPath','/'.join(source))
 oid=f.Objects.AddBrep(b,a);assert oid!=System.Guid.Empty
 dormids.append(dict(id=str(oid),floor=fl,role=role))
def leaf(a,b,z,thickness,height,u0=0,u1=1,offset=0):
 dx,dy=b[0]-a[0],b[1]-a[1];ll=math.hypot(dx,dy)
 nx,ny=-dy/ll,dx/ll
 ps=[(a[0]+dx*u+nx*h,a[1]+dy*u+ny*h) for u,h in [(u0,offset-thickness/2),(u1,offset-thickness/2),(u1,offset+thickness/2),(u0,offset+thickness/2)]]
 c=curve(ps+[ps[0]],z)
 return G.Extrusion.Create(c,height,True).ToBrep()
for fl,row in dp.items():
 z=row['z']
 try:dw=shell(row)
 except Exception:dw=dorm_banded(fl,row)
 for g in dw:adddorm(g,fl,'wall_solid','宿舍墙-CAD原位重建')
 for q in row['windows']:
  adddorm(leaf(q['a'],q['b'],z+1200,18,1200,.002,.998),fl,'window_simple','宿舍楼梯间窗',q['source'])
 for q in row['doors']:
  kind=q['kind']
  if kind=='推拉门':
   for low,hi,side in [(.006,.513,-18),(.487,.994,18)]:
    adddorm(leaf(q['a'],q['b'],z+10,30,2170,low,hi,side),fl,'door_solid',kind,q['source'])
  else:adddorm(leaf(q['a'],q['b'],z+12,25,2170,.01,.99),fl,'door_solid',kind,q['source'])
for o in dormold:
 oid=o.Attributes.ObjectId
 if str(oid) not in dorm_keep:remove(o)
path=W/'wall-door-window-v8.3dm'
assert not path.exists() and f.Write(str(path),8)
counts=dict(collections.Counter(p['role'] for p in panels))
q=dict(path=str(path),removed_ids=removed,walls=walls,retained_walls=retained_walls,panels=panels,dorm=dormids,counts=counts)
(W/'merge-report.json').write_text(json.dumps(q,ensure_ascii=False,indent=2))
print(json.dumps({'walls':len(walls),'panels':counts,'dorm':dict(collections.Counter(a['role'] for a in dormids))},ensure_ascii=False))
