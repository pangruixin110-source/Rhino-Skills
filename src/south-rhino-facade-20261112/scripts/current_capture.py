VIEW='perspective';SELECT=False;FOCUS='dorm';DIRECTION=[-1, 1, -0.5]
import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-20261112/';ids=json.load(open(r+'facade-created-ids.json'));data=json.load(open(r+'facade-adapted.json',encoding='utf-8'));subset=ids if FOCUS=='all' else [sid for sid,x in zip(ids,data['instances']) if x['zone']=='Dormitory'];bb=G.BoundingBox.Empty;doc.Objects.UnselectAll()
for sid in subset:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
selected=len(list(doc.Objects.GetSelectedObjects(False,False)));assert selected==len(subset)
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.GetDisplayMode(System.Guid(json.load(open(r+'display-mode.json'))['modeid']))
if VIEW=='perspective':v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(*DIRECTION),True)
zoom=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
if not SELECT:doc.Objects.UnselectAll()
doc.Views.Redraw();ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=2000 _Height=1500 _Enter',False);result={'capture':ok,'zoom':zoom,'selected_for_zoom':selected,'selected_at_capture':len(list(doc.Objects.GetSelectedObjects(False,False))),'view':VIEW,'focus':FOCUS}
