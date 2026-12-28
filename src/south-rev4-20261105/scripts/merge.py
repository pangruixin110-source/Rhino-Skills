import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';plan=json.load(open(r+'change-plan.json'));parts=Rhino.FileIO.File3dm.Read(r+'all-parts.3dm');assert parts.Objects.Count==986
for item in parts.Objects:
 g=item.Geometry
 if not g.IsValid:raise Exception('Invalid parts before merge')
 if isinstance(g,G.InstanceReferenceGeometry) and doc.InstanceDefinitions.FindId(g.ParentIdefId) is None:raise Exception('Missing block def')
created=[]
for item in parts.Objects:
 a=item.Attributes.Duplicate();a.ObjectId=System.Guid.Empty;f=a.GetUserString('AIFloor');zone=a.GetUserString('BuildingZone');role=a.GetUserString('AIRole');idx=a.GetUserString('TargetLayerIndex')
 if idx:a.LayerIndex=int(idx)
 else:a.LayerIndex=next(l.Index for l in doc.Layers if l.FullPath=='AI建模::'+f+'::'+a.GetUserString('TargetSourceLayer'))
 a.SetUserString('AIRevision','4')
 if zone=='Dormitory':
  a.SetUserString('FloorBase',str(['1F','2F','3F','4F','5F','6F','RF'].index(f)*3600));a.SetUserString('FloorHeight','3600')
  if role=='window_plane':a.SetUserString('Height','1750');a.SetUserString('ActualInstanceHeight','1750')
 g=item.Geometry
 if isinstance(g,G.InstanceReferenceGeometry):oid=doc.Objects.AddInstanceObject(doc.InstanceDefinitions.FindId(g.ParentIdefId).Index,g.Xform,a)
 else:oid=doc.Objects.Add(g,a)
 if oid==System.Guid.Empty:raise Exception('Add failed')
 created.append(str(oid))
for sid in plan['remove_ids']:
 oid=System.Guid(sid);doc.Objects.Show(oid,True)
 if not doc.Objects.Delete(oid,True):raise Exception('Delete failed '+sid)
report={'created_ids':created,'removed_ids':plan['remove_ids']};json.dump(report,open(r+'merge-report.json','w'));doc.Strings.SetString('Revision4','原第三版局部修改；柱按层高；宿舍1F-6F各3600，屋面21600；36樘双扇推拉门及墙洞；同标高补板融合后独立分区。');doc.Views.Redraw();result={'added':len(created),'removed':len(plan['remove_ids'])}
