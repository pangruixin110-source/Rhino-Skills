import Rhino,System,json,hashlib
from pathlib import Path
from collections import defaultdict
G=Rhino.Geometry;W=Path('.//artifacts/south-curved-stair-direction-20261127');B=W.parent/'south-gf-2f-curved-stairs-20261127';P=json.loads((B/'package.json').read_text());source=P['desktop_model'];F=Rhino.FileIO.File3dm.Read(source);Old=Rhino.FileIO.File3dm.Read(source);S=Rhino.FileIO.File3dm.Read(source)
# Standalone retains exact model coordinates and the original layer hierarchy, no other geometry.
for o in list(S.Objects):S.Objects.Delete(o.Attributes.ObjectId)
LM={'stair_body':'AI建模::楼梯重建::楼梯::梯段','stair_side_panel':'AI建模::楼梯重建::楼梯::侧板','stair_tread_finish':'AI建模::楼梯重建::楼梯::踏面饰面','stair_handrail':'AI建模::楼梯重建::扶手','stair_guardrail':'AI建模::楼梯重建::扶手栏杆','stair_handrail_path':'AI建模::楼梯重建::扶手轨道参考'}
removed=[]
for o in list(F.Objects):
 if (o.Attributes.GetUserString('StairAssembly')or'').startswith('curved-2F'):
  removed.append(str(o.Attributes.ObjectId));assert F.Objects.Delete(o.Attributes.ObjectId)
assert len(removed)==53,len(removed)
added=[];groups=defaultdict(list)
for name in ['new-stairs.3dm','扶手扫略-最终连贯件.3dm','GH栏杆-真实落脚-最终件.3dm']:
 part=Rhino.FileIO.File3dm.Read(str(W/name))
 for o in part.Objects:
  a=o.Attributes.Duplicate();a.RemoveFromAllGroups();role=a.GetUserString('AIRole');path=LM[role];a.LayerIndex=next(l.Index for l in F.Layers if l.FullPath==path);a.SetUserString('UpdateRevision','20261127 弧形梯高低端反向；原XY不变，低端0高端4800');a.SetUserString('StairDirection','Ascending +X; downhill nose -X');a.WireDensity=-1
  g=o.Geometry.Duplicate();assert g.IsValid
  if isinstance(g,G.Brep)and g.IsSolid and g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
  sid=F.Objects.Add(g,a);assert sid==a.ObjectId;S.Objects.Add(g,a);added.append({'id':str(sid),'role':role,'name':a.Name,'layer':path})
  if role!='stair_handrail_path':groups['楼梯'if role in ['stair_body','stair_side_panel','stair_tread_finish']else'扶手'if role=='stair_handrail'else'栏杆'].append(str(sid))
for category,ids in groups.items():
 name='南方某小学_1F至2F弧形_'+category+'_20261127方向纠正'
 for target in [F,S]:
  gi=target.AllGroups.AddGroup();target.AllGroups.FindIndex(gi).Name=name
  for sid in ids:target.Objects.FindId(System.Guid(sid)).Attributes.AddToGroup(gi)
F.Strings.SetString('最新更新','20261127仅将1F至2F弧形景观楼梯高低端纠正；XY不变，+X上行0→4800，扶手栏杆侧板及下行鼻口同步。其他6005对象保持。')
S.Strings.SetString('文件用途','仅首层至二层弧形楼梯方向纠正独立件，保持项目世界坐标。替换原曲梯完整53对象，勿与旧曲梯叠加；不含楼板或其他建筑组件。')
full=W/'20261127-首层至二层弧形楼梯方向纠正-完整模型-第1次修改.3dm';single=W/'20261127-首层至二层弧形楼梯方向纠正-独立楼梯-第1次修改.3dm'
assert not full.exists()and not single.exists();assert F.Write(str(full),8);assert S.Write(str(single),8)
N=Rhino.FileIO.File3dm.Read(str(full));T=Rhino.FileIO.File3dm.Read(str(single));nn={str(o.Attributes.ObjectId):o for o in N.Objects};unchanged=0
for o in Old.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in removed:continue
 n=nn[sid];assert o.Geometry.DataCRC(0)==n.Geometry.DataCRC(0),(sid,'geometry');aa=o.Attributes.Duplicate();bb=n.Attributes.Duplicate();assert Old.AllLayers.FindIndex(aa.LayerIndex).Id==N.AllLayers.FindIndex(bb.LayerIndex).Id;aa.LayerIndex=bb.LayerIndex
 for prop in aa.GetType().GetProperties():
  if not prop.CanRead or prop.GetIndexParameters().Length or prop.Name=='UserData':continue
  assert str(prop.GetValue(aa))==str(prop.GetValue(bb)),(sid,prop.Name)
 assert list(aa.GetGroupList()or[])==list(bb.GetGroupList()or[]);assert {k:aa.GetUserString(k)for k in aa.GetUserStrings().AllKeys}=={k:bb.GetUserString(k)for k in bb.GetUserStrings().AllKeys};unchanged+=1
assert unchanged==6005
# Actual saved tread top surfaces: direction, 10mm upward skin, nose only downhill (-X).
cells=json.loads((W/'stair-build-report.json').read_text())['curved_cells'];oldcells=json.loads((B/'stair-build-report.json').read_text())['curved_cells'];arcs=0;solids=0;body=[];sides=[];tops=[]
for o in T.Objects:
 g=o.Geometry;a=o.Attributes;role=a.GetUserString('AIRole');assert g.IsValid
 if role=='stair_tread_finish':
  i=int(a.GetUserString('Cell'));c=cells[i];old=oldcells[i];assert c['z']==150*i and c['x0']==old['x0']and c['x1']==old['x1'];bb=g.GetBoundingBox(True);assert abs(bb.Min.X-(c['x0']-10))<.001 and abs(bb.Max.X-c['x1'])<.001;assert abs(bb.Min.Z-c['z'])<.001 and abs(bb.Max.Z-c['z']-10)<.001;assert g.IsSolid and len(g.DuplicateNakedEdgeCurves(True,True)or[])==0;tops.append([i,c['x0'],c['x1'],c['z']]);solids+=1
 if role=='stair_handrail':assert g.IsSolid and not list(g.DuplicateNakedEdgeCurves(True,True)or[]);solids+=1
 if role=='stair_body':body.append(g)
 if role=='stair_side_panel':sides.append(g)
 if isinstance(g,G.Brep):
  for e in g.Edges:
   if e.TryGetArc()[0]:arcs+=1
assert len(tops)==33 and tops[0][3]==0 and tops[-1][3]==4800 and arcs>0
joined=G.Brep.JoinBreps(body+sides,.01);nonmanifold=sum(1 for b in joined for e in b.Edges if e.Valence==G.EdgeAdjacency.NonManifold);assert nonmanifold==0
# Body horizontal footprints and heights agree with exact CAD cells, independent of skin.
horizontal=[]
for b in body:
 for face in b.Faces:
  bb=face.DuplicateFace(False).GetBoundingBox(True)
  if bb.Max.Z-bb.Min.Z<.001:horizontal.append((bb.Min.X,bb.Max.X,bb.Min.Z,G.AreaMassProperties.Compute(face).Area))
assert len(horizontal)==33
for c in cells:
 hit=[q for q in horizontal if abs(q[0]-c['x0'])<.001 and abs(q[1]-c['x1'])<.001 and abs(q[2]-c['z'])<.001];assert len(hit)==1;assert abs(hit[0][3]-c['curve_area'])<.01
h=json.loads((W/'gh-final-bake-report.json').read_text());assert h['reopen_solve_passed']and h['post_endpoint_checks']==227
report={'passed':True,'source':source,'source_sha256':P['model_sha256'],'full_path':str(full),'single_path':str(single),'removed':removed,'added':added,'unchanged_objects':unchanged,'full_objects':len(list(N.Objects)),'single_objects':len(list(T.Objects)),'groups':groups,'direction':'Ascending +X from0 to4800; prior descending +X reversed','horizontal_faces':33,'risers':32,'rise':150,'skin_up':10,'nose_downhill_minus_X':10,'xy_control_unchanged':True,'actual_arc_edges':arcs,'closed_solids':solids,'nonmanifold_edges':nonmanifold,'posts_verified':227,'host':str(Rhino.RhinoApp.Version),'file_format':8}
(W/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({k:v for k,v in report.items()if k not in ['removed','added','groups']})
