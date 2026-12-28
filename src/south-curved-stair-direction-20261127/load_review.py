import Rhino,System,json
from pathlib import Path
W=Path('.//artifacts/south-curved-stair-direction-20261127');J=json.loads((W/'validation.json').read_text());F=Rhino.FileIO.File3dm.Read(J['single_path']);S=Rhino.FileIO.File3dm();S.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;S.Settings.ModelAbsoluteTolerance=.001;needed={o.Attributes.LayerIndex for o in F.Objects}
for i in list(needed):
 l=F.AllLayers.FindIndex(i)
 while l.ParentLayerId!=System.Guid.Empty:
  l=F.AllLayers.FindId(l.ParentLayerId);needed.add(l.Index)
for l in F.Layers:
 if l.Index in needed:S.AllLayers.Add(Rhino.DocObjects.Layer.FromJSON(l.ToJSON(Rhino.FileIO.SerializationOptions())))
for o in F.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=S.AllLayers.FindId(F.AllLayers.FindIndex(a.LayerIndex).Id).Index;a.RemoveFromAllGroups();S.Objects.Add(o.Geometry,a)
for category,ids in J['groups'].items():
 gi=S.AllGroups.AddGroup();S.AllGroups.FindIndex(gi).Name='南方某小学_1F至2F弧形_'+category+'_20261127方向纠正'
 for sid in ids:S.Objects.FindId(System.Guid(sid)).Attributes.AddToGroup(gi)
S.Strings.SetString('文件用途','仅首层至二层弧形楼梯；已对调高低端，低端0高端4800；保持项目世界坐标；含楼梯/侧板/饰面、扶手、栏杆三个独立组，2条隐藏参考轨道。替换旧曲梯，不要叠加；不含楼板或其他构件。')
p=W/'独立楼梯-净化预览.3dm';assert not p.exists();assert S.Write(str(p),8)
D=__rhino_doc__;assert D.Objects.Count==0
D.ModelUnitSystem=Rhino.UnitSystem.Millimeters;D.ModelAbsoluteTolerance=.001
for l in S.Layers:
 if D.Layers.FindId(l.Id) is None:D.Layers.Add(l)
for o in S.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=D.Layers.FindId(S.AllLayers.FindIndex(a.LayerIndex).Id).Index;a.RemoveFromAllGroups();assert D.Objects.Add(o.Geometry,a)==a.ObjectId
for category,ids in J['groups'].items():
 name='南方某小学_1F至2F弧形_'+category+'_20261127方向纠正';D.Groups.Add(name,System.Array[System.Guid]([System.Guid(s)for s in ids]));D.Objects.UnselectAll();assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-SelGroup "'+name+'" _Enter',False);assert {str(o.Id)for o in D.Objects.GetSelectedObjects(False,False)}==set(ids)
import clr;clr.AddReference('Grasshopper');import Grasshopper as GH
for d in GH.Instances.DocumentServer:
 for o in d.Objects:
  if hasattr(o,'Hidden'):o.Hidden=True
 if hasattr(d,'PreviewMode'):d.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
D.Views.Redraw();J.update(review_serial=int(D.RuntimeSerialNumber),clean_preview=str(p),selection_groups_verified=3);(W/'validation.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({'serial':int(D.RuntimeSerialNumber),'objects':D.Objects.Count,'layers':S.Layers.Count,'groups_verified':3})
