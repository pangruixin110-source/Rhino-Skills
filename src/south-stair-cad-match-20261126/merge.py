import Rhino,System,json
from pathlib import Path
W=Path('.//artifacts/south-stair-cad-match-20261126');source='.//artifacts/south-lower-teaching-walls-20261126/20261126-宿舍下部一二层教学楼墙体补全-第3次修改.3dm';F=Rhino.FileIO.File3dm.Read(source);original=Rhino.FileIO.File3dm.Read(source);removed=[];added=[];L={l.FullPath:l.Index for l in F.Layers}
for o in list(F.Objects):
 a=o.Attributes;r=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor');core=a.GetUserString('StairCore')or''
 if core in ['landscape-grand','landscape-1F']and r in ['landscape_stair_solid','landscape_stair_surface','stair_handrail','stair_handrail_path','stair_guardrail']:
  removed.append(str(o.Id));assert F.Objects.Delete(o.Id)
for fn in ['1F-corrected-parts.3dm','3F-corrected-parts.3dm','扶手扫略-复核件.3dm','GH栏杆烘焙-复核件.3dm']:
 P=Rhino.FileIO.File3dm.Read(str(W/fn))
 for o in P.Objects:
  a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor')
  if fl=='2F':continue
  ln='台阶实体'if role=='landscape_stair_solid'else'踏面踢面'if role=='landscape_stair_surface'else'扶手栏杆'if role=='stair_guardrail'else'扶手';a.LayerIndex=L['AI建模::景观台阶::'+ln];a.SetUserString('AIRun','south-stair-cad-match-20261126');a.SetUserString('StairType','landscape');a.SetUserString('BuildingZone','Teaching');sid=F.Objects.Add(o.Geometry.Duplicate(),a);added.append({'id':str(sid),'role':role,'floor':fl,'name':a.Name})
assert len(removed)==17 and len(added)==17,(len(removed),len(added))
F.Strings.SetString('最新更新','20261126 景观台阶CAD投影修正：1F完整平台补全；3F按原CAD分区、L形转折与开放底部，190/570mm，舞台5750，8同标高平台分缝；对应扶手与原GH栏杆联动；2F和其他全部构件保持');path=W/'20261126-景观台阶CAD及平台修正-第2次修改.3dm';assert F.Write(str(path),8);B=Rhino.FileIO.File3dm.Read(str(path));dest={str(o.Id):o for o in B.Objects};unchanged=0;protected=0;dorm=0
for o in original.Objects:
 sid=str(o.Id)
 if sid in removed:continue
 n=dest[sid];g=o.Geometry;h=n.Geometry
 if g.DataCRC(0)!=h.DataCRC(0):assert isinstance(g,Rhino.Geometry.InstanceReferenceGeometry)and g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,k]==h.Xform[i,k]for i in range(4)for k in range(4)),sid
 for k in ['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','WireDensity']:assert getattr(o.Attributes,k)==getattr(n.Attributes,k),(sid,k)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert {k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys}=={k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys};assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);unchanged+=1;lp=original.Layers[o.Attributes.LayerIndex].FullPath;protected+=lp.startswith('本人建模');dorm+=lp.startswith('AI建模::宿舍')
for l in original.Layers:assert l.DataCRC(0)==next(x for x in B.Layers if x.Id==l.Id).DataCRC(0)
J={'passed':True,'source':source,'path':str(path),'removed':removed,'added':added,'unchanged_objects':unchanged,'personal_unchanged':protected,'dorm_unchanged':dorm,'format':8,'host':str(Rhino.RhinoApp.Version),'cad_3F':json.loads((W/'3F-cad-comparison.json').read_text()),'cad_1F':json.loads((W/'1F-cad-comparison.json').read_text())};(W/'final-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({k:v for k,v in J.items()if k not in ['removed','added']})
# Independent review file retains original layer table and selected modified parts only.
for o in list(B.Objects):
 if str(o.Id)not in {x['id']for x in added}:B.Objects.Delete(o.Id)
assert B.Write(str(W/'20261126-景观台阶CAD及平台-独立审阅件-第2次.3dm'),8)
