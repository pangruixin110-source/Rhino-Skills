import Rhino,System,json,os
W='.//artifacts/south-dorm-fix-20261123/';J=json.load(open(W+'build-report.json'));ids=set(r['id']for r in J['added'])|set(r['id']for r in J['changed_attributes']if r['role']!='stair_handrail_path');bb=Rhino.Geometry.BoundingBox.Empty;doc.Objects.UnselectAll();n=0
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid))
 if o is not None and not o.IsHidden:o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True));n+=1
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(Rhino.Geometry.Vector3d(-1,1,-.7),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb);doc.Views.Redraw()
path=W+'20261123-宿舍图层墙体及推拉门修正-第2次修改.3dm';assert not os.path.exists(path);opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=8;opts.SuppressDialogBoxes=True;opts.UpdateDocumentPath=True;assert doc.WriteFile(path,opts);doc.Modified=False;J['checkpoint']=J['full'];J['full']=path;J['final']=path;json.dump(J,open(W+'build-report.json','w'),ensure_ascii=False,indent=2);result={'saved':path,'selected':n,'serial':doc.RuntimeSerialNumber,'modified':doc.Modified}
