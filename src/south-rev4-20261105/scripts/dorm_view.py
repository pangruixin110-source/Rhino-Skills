import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';show=[]
for sid in json.load(open(r+'generated-ids.json')):
 o=doc.Objects.FindId(System.Guid(sid));b=o.Geometry.GetBoundingBox(True);a=o.Attributes;dorm=a.GetUserString('BuildingZone')=='Dormitory' or (b.Min.X>=80000 and b.Max.X<=101200 and b.Min.Y>=87500 and b.Max.Y<=104000)
 want=dorm and a.GetUserString('AIFloor') in ['1F','2F','3F','4F','5F','6F']
 if want:doc.Objects.Show(o.Id,True);show.append(o)
 else:doc.Objects.Hide(o.Id,True)
doc.Objects.UnselectAll();bb=G.BoundingBox.Empty
for o in show:o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.6),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb);doc.Objects.UnselectAll();doc.Views.Redraw();ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1800 _Height=1300 _Enter',False);result={'capture':ok,'objects':len(show)}
