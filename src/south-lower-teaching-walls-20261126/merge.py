import Rhino,System,json,math,collections,importlib.util
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-lower-teaching-walls-20261126');R=str(W)+'/';P=json.loads((W/'new-plan.json').read_text());source='.//artifacts/south-landscape-stairs-20261126/20261126-景观台阶及扶手修正-第2次修改.3dm';f=Rhino.FileIO.File3dm.Read(source);parts=Rhino.FileIO.File3dm.Read(str(W/'wall-parts.3dm'));changed=[];addedwalls=[];wallqa=[]
def volume(b):return abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)
def target(role):return next(l.Index for l in f.Layers if l.FullPath=='AI建模::'+{'wall_solid':'建-墙-砖','window_plane':'建-窗','door_plane':'建-门'}[role])
for o in parts.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=target('wall_solid');fl=a.GetUserString('AIFloor');b=o.Geometry.DuplicateBrep()
 if fl=='1F':
  old=f.Objects.FindId(System.Guid('b7401843-779c-45f7-9217-d22cbfeb871a'));assert old;oldv=volume(old.Geometry);patchv=volume(b);bs=G.Brep.CreateBooleanUnion([old.Geometry,b],.001);assert bs and len(bs)==1;g=bs[0];g.MergeCoplanarFaces(.001,.001);assert g.IsValid and g.IsSolid;newv=volume(g);assert abs(newv-oldv-patchv)<max(1,newv*1e-7)
  # Cut the new union back outside the added XY zone and verify the old material remains.
  cutter=G.BoundingBox(G.Point3d(80000,87500,-10000),G.Point3d(101200,104000,30000)).ToBrep();outside=G.Brep.CreateBooleanDifference(g,cutter,.001);assert outside;outsidev=sum(volume(x)for x in outside);assert abs(outsidev-oldv)<max(1,oldv*1e-7),(outsidev,oldv)
  at=old.Attributes.Duplicate();sid=at.ObjectId;assert f.Objects.Delete(sid);at.SetUserString('ScopeRepair','20261126 宿舍下部1F属于教学楼；补区且旧区体积保持');at.SetUserString('RepairRun','south-lower-teaching-walls-20261126');f.Objects.AddBrep(g,at);changed.append(str(sid));wallqa.append({'floor':fl,'id':str(sid),'old_volume':oldv,'patch_volume':patchv,'union_volume':newv,'old_outside_zone_volume':outsidev,'solid':g.IsSolid,'faces':g.Faces.Count})
 else:
  a.Name=fl+'-教学楼宿舍下部补墙';a.SetUserString('AIRun','south-lower-teaching-walls-20261126-mail174');a.SetUserString('BuildingUse','Teaching; below dormitory');sid=f.Objects.AddBrep(b,a);addedwalls.append(str(sid));wallqa.append({'floor':fl,'id':str(sid),'solid':b.IsSolid,'volume':volume(b),'faces':b.Faces.Count})
# Reuse identical existing definitions; add only missing windows/doors from this repair scope.
text=Path('.//artifacts/south-update-20261125/merge_building.py').read_text();snippet=text[text.index('blocks={};panels=[];adddef='):text.index("path=R+'building-updated.3dm'")];snippet=snippet.replace('blocks={};panels=[];adddef=',"blocks={d.Name:d.Index for d in f.InstanceDefinitions};panels=[];adddef=").replace("'south-update-20261125-mail174'","'south-lower-teaching-walls-20261126-mail174'");exec(snippet)
for p in panels:
 o=f.Objects.FindId(System.Guid(p['id']));a=o.Attributes.Duplicate();a.SetUserString('BuildingUse','Teaching; below dormitory');# independently replace attributes through file table
 geo=o.Geometry.Duplicate();f.Objects.Delete(a.ObjectId);f.Objects.Add(geo,a)
f.Strings.SetString('最新更新','20261126 宿舍下部1F/2F教学楼墙门窗补全；3F以上宿舍/本人建模/所有台阶保持')
path=W/'20261126-宿舍下部一二层教学楼墙体补全-第1次修改.3dm';assert not path.exists();assert f.Write(str(path),8)
A=Rhino.FileIO.File3dm.Read(source);B=Rhino.FileIO.File3dm.Read(str(path));dest={str(o.Attributes.ObjectId):o for o in B.Objects};unchanged=0;protected=0;dorm=0;stairs=0;newids=addedwalls+[p['id']for p in panels]
for o in A.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in changed:continue
 n=dest[sid];g=o.Geometry;h=n.Geometry
 if g.DataCRC(0)!=h.DataCRC(0):assert isinstance(g,G.InstanceReferenceGeometry)and g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,k]==h.Xform[i,k]for i in range(4)for k in range(4)),sid
 for k in ['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','WireDensity']:assert getattr(o.Attributes,k)==getattr(n.Attributes,k),(sid,k)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert {k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys}=={k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys};assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);unchanged+=1
 lp=A.Layers[o.Attributes.LayerIndex].FullPath
 if lp.startswith('本人建模'):protected+=1
 if lp.startswith('AI建模::宿舍'):dorm+=1
 if 'stair'in(o.Attributes.GetUserString('AIRole')or''):stairs+=1
for l in A.Layers:assert l.DataCRC(0)==next(q for q in B.Layers if q.Id==l.Id).DataCRC(0)
# Full room-air check on both finalized wall groups, not just the added patch.
s=importlib.util.spec_from_file_location('kernel','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');K=importlib.util.module_from_spec(s);s.loader.exec_module(K);Q=json.loads((W/'qa-plan.json').read_text());air={}
for fl,q in Q.items():
 bs=[o.Geometry for o in B.Objects if o.Attributes.GetUserString('AIRole')=='wall_solid'and o.Attributes.GetUserString('AIFloor')==fl];air[fl]=K.audit_air_columns(bs,q['rooms'],.001)
 for t in q['tests']:assert any(g.IsPointInside(G.Point3d(*t['point']),.001,True)for g in bs)==t['solid'],(fl,t)
report={'passed':True,'source':source,'path':str(path),'changed_existing_walls':changed,'added_wall_ids':addedwalls,'panels':panels,'counts':dict(collections.Counter(p['role']for p in panels)),'new_ids':newids,'wall_qa':wallqa,'room_air':air,'unchanged_original_objects':unchanged,'protected_personal':protected,'protected_dorm_3F_above':dorm,'protected_stair_related':stairs,'format':8,'host':str(Rhino.RhinoApp.Version)};(W/'final-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({k:v for k,v in report.items()if k not in ['panels','room_air','new_ids','wall_qa']})
