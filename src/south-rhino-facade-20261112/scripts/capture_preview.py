import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-20261112/';ids=json.load(open(r+'facade-created-ids.json'));bb=G.BoundingBox.Empty
doc.Objects.UnselectAll()
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb);doc.Objects.UnselectAll();doc.Views.Redraw();ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=2000 _Height=1500 _Enter',False);result={'capture':ok,'facade':len(ids)}
