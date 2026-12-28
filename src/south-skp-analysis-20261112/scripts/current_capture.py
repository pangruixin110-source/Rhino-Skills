MODE='facade';VIEW='perspective';SELECT=False
import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-skp-analysis-20261112/';fid=json.load(open(r+'facade-rhino-ids.json'));mid=json.load(open(r+'main-rhino-ids.json'));data=json.load(open(r+'facade-review.json',encoding='utf-8'));bb=G.BoundingBox.Empty
for sid in fid:
 o=doc.Objects.FindId(System.Guid(sid));doc.Objects.Show(o.Id,True);bb.Union(o.Geometry.GetBoundingBox(True))
for sid in mid:
 if MODE=='facade':doc.Objects.Hide(System.Guid(sid),True)
 else:doc.Objects.Show(System.Guid(sid),True)
doc.Objects.UnselectAll()
for sid in fid:doc.Objects.FindId(System.Guid(sid)).Select(True)
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.GetDisplayMode(System.Guid(json.load(open(r+'display-mode.json'))['modeid']))
if VIEW=='perspective':
 v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.9),True)
ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
if not SELECT:doc.Objects.UnselectAll()
doc.Views.Redraw();cap=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=2000 _Height=1500 _Enter',False);result={'capture':cap,'zoom':ok,'mode':MODE,'view':VIEW,'selected':len(list(doc.Objects.GetSelectedObjects(False,False)))}
