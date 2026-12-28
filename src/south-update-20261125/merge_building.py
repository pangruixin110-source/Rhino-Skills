import Rhino,System,json,math,os,collections
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';P=json.load(open(R+'new-plan.json'));f=Rhino.FileIO.File3dm.Read(R+'slabs-updated.3dm');old=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Teaching'and o.Attributes.GetUserString('AIRole')in['wall_solid','window_plane','door_plane']];removed=[str(o.Attributes.ObjectId)for o in old]
for o in old:assert f.Objects.Delete(o.Attributes.ObjectId)
layerpaths={l.FullPath:l.Index for l in f.Layers};print(layerpaths)
# Preserve the established component-only layer tree.
def target(role):
 stem={'wall_solid':'建-墙-砖','window_plane':'建-窗','door_plane':'建-门'}[role];hits=[l for l in f.Layers if l.FullPath=='AI建模::'+stem];assert len(hits)==1,(role,stem);return hits[0].Index
parts=Rhino.FileIO.File3dm.Read(R+'wall-parts.3dm');walls=[]
for o in parts.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=target('wall_solid');f.Objects.AddBrep(o.Geometry.DuplicateBrep(),a);walls.append(str(a.ObjectId))
blocks={};panels=[];adddef=next(m for m in f.InstanceDefinitions.GetType().GetMethods()if m.Name=='Add'and len(m.GetParameters())==5 and m.GetParameters()[3].ParameterType==System.Type.GetType('Rhino.Geometry.GeometryBase, RhinoCommon'))
def panel(role,fl,aa,bb,z,height,width_override=None,span=None,module=None):
 start=G.Point3d(aa[0],aa[1],z);end=G.Point3d(bb[0],bb[1],z);width=start.DistanceTo(end);nom=round(width,2);h=round(height,2);label='窗_600模数'if role=='window_plane'and abs(nom-600)<.01 else('窗_端部余量'if role=='window_plane'else'门_洞口');name='XF174_'+label+'_W'+format(nom,'.2f').rstrip('0').rstrip('.')+'_H'+format(h,'.2f').rstrip('0').rstrip('.')
 if name not in blocks:
  geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,h)).ToBrep();da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=adddef.Invoke(f.InstanceDefinitions,System.Array[System.Object]([name,'南方某小学 UID174；实际尺寸毫米；600模数与精确余量分别命名',G.Point3d.Origin,geo,da]));assert idx>=0;blocks[name]=idx
 u=end-start;u.Unitize();xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=-u.Y;xf.M11=u.X;xf.M22=height/h;xf.M03=start.X;xf.M13=start.Y;xf.M23=start.Z;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=target(role);a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+name;a.WireDensity=-1
 for k,v in {'AIRun':'south-update-20261125-mail174','AIRole':role,'AIFloor':fl,'BuildingZone':'Teaching','SourceCADMailUID':174,'BlockName':name,'Width':width,'Height':height,'BlockHeight':height,'BlockStart':json.dumps([start.X,start.Y,start.Z]),'BlockEnd':json.dumps([end.X,end.Y,end.Z]),'FloorBase':P[fl]['z'],'FloorHeight':P[fl]['height'],'OpeningSpan':span,'ModuleIndex':module,'WindowBottom':z if role=='window_plane'else'','WindowTop':z+height if role=='window_plane'else'','BeamDepthFromUpperFloor':830 if role=='window_plane'else'','DoorThreshold':0 if role=='door_plane'else''}.items():a.SetUserString(k,str(v))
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
path=R+'building-updated.3dm';assert not os.path.exists(path);assert f.Write(path,8);json.dump({'path':path,'removed_ids':removed,'walls':walls,'panels':panels,'block_definitions':blocks,'counts':dict(collections.Counter(p['role']for p in panels))},open(R+'building-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'removed':len(removed),'walls':len(walls),'counts':dict(collections.Counter(p['role']for p in panels)),'definitions':len(blocks)}
