import Rhino,System,json
from pathlib import Path
W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);D=Rhino.RhinoDoc.FromRuntimeSerialNumber(268435460)
# Save both final review viewports framed on all updated geometry.
shot={'view':'Perspective','selected':True};exec((W/'capture.py').read_text())
for o in F.Objects:
 if o.Attributes.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:continue
 sid=o.Attributes.ObjectId
 if not D.Objects.FindId(sid):continue
 if o.Attributes.Mode==Rhino.DocObjects.ObjectMode.Hidden:D.Objects.Hide(sid,True)
 else:D.Objects.Show(sid,True)
# The sourceCAD and empty document are owned by this task; save any changed state before normalquit.
opt=Rhino.FileIO.FileWriteOptions();opt.FileVersion=9;opt.SuppressDialogBoxes=True;opt.UpdateDocumentPath=True
for doc in Rhino.RhinoDoc.OpenDocuments(True):
 if doc.RuntimeSerialNumber==D.RuntimeSerialNumber:continue
 if doc.Modified:
  target=W/('源图临时会话-'+str(doc.RuntimeSerialNumber)+'-Rhino9.3dm');assert doc.WriteFile(str(target),opt);doc.Modified=False
recovery=W/'会话恢复-GF升板弧形楼梯-Rhino9.3dm';assert D.WriteFile(str(recovery),opt);D.Modified=False;R=Rhino.FileIO.File3dm.Read(str(recovery));F.Views.Clear()
for v in R.Views:F.Views.Add(v)
path=W/'20261127-GF升板弧形楼梯及楼板梯坡更新-第6次修改.3dm';assert not path.exists();assert F.Write(str(path),8);B=Rhino.FileIO.File3dm.Read(str(path));old={str(o.Attributes.ObjectId):o for o in F.Objects};now={str(o.Attributes.ObjectId):o for o in B.Objects};assert old.keys()==now.keys()
for sid,o in old.items():assert o.Geometry.DataCRC(0)==now[sid].Geometry.DataCRC(0),(sid,'save geometry')
Base=Rhino.FileIO.File3dm.Read(J['source']);removed={r['id']for r in J['removed']};checked=0
for o in Base.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in removed:continue
 n=now[sid];assert n.Geometry.DataCRC(0)==o.Geometry.DataCRC(0);aa=o.Attributes.Duplicate();bb=n.Attributes.Duplicate();assert str(Base.AllLayers.FindIndex(aa.LayerIndex).Id)==str(B.AllLayers.FindIndex(bb.LayerIndex).Id);aa.LayerIndex=bb.LayerIndex
 for prop in aa.GetType().GetProperties():
  if not prop.CanRead or prop.GetIndexParameters().Length or prop.Name=='UserData':continue
  assert str(prop.GetValue(aa))==str(prop.GetValue(bb)),(sid,prop.Name)
 assert list(aa.GetGroupList()or[])==list(bb.GetGroupList()or[]);assert {k:aa.GetUserString(k)for k in aa.GetUserStrings().AllKeys}=={k:bb.GetUserString(k)for k in bb.GetUserStrings().AllKeys};checked+=1
assert checked==5911
for lid in J['repaired_layer_ids']:assert B.AllLayers.FindId(System.Guid(lid)).FullPath.startswith('AI建模::楼梯重建::楼梯::')
for g in J['groups']:
 group=B.AllGroups.FindName(g['name']);actual={str(o.Attributes.ObjectId)for o in B.Objects if group.Index in list(o.Attributes.GetGroupList()or[])};assert actual==set(g['ids'])
J.update(validated_checkpoint=J['path'],path=str(path),session_recovery=str(recovery),saved_reopened=True,views=B.Views.Count,geometry_attribute_unchanged_verified=checked,final_object_count=B.Objects.Count);(W/'final-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({'final':str(path),'objects':B.Objects.Count,'unchanged_original':checked,'views':B.Views.Count,'saved':True})
