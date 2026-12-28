VIEW='perspective';SELECT=False;FOCUS='dorm'
import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-update-20261117/';ids=json.load(open(r+'merge-journal.json'))['created_ids'];doc.Objects.UnselectAll();bb=G.BoundingBox.Empty;subset=[]
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));assert o and not o.IsDeleted
 if FOCUS=='dorm' and o.Attributes.GetUserString('BuildingZone')!='Dormitory':continue
 if FOCUS=='level' and o.Attributes.GetUserString('AIFloor')!='3F':continue
 o.Select(True);subset.append(sid);bb.Union(o.Geometry.GetBoundingBox(True))
selected=len(list(doc.Objects.GetSelectedObjects(False,False)));assert selected==len(subset)
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;mode=Rhino.Display.DisplayModeDescription.FindByName('南方某小学_立面审阅') or Rhino.Display.DisplayModeDescription.FindByName('Shaded');v.ActiveViewport.DisplayMode=mode
if VIEW=='perspective':v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.65),True)
zoom=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
if not SELECT:doc.Objects.UnselectAll()
doc.Views.Redraw();ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1800 _Height=1250 _Enter',False);result={'capture':ok,'zoom':zoom,'selected_for_zoom':selected,'selected_at_capture':len(list(doc.Objects.GetSelectedObjects(False,False))),'view':VIEW,'focus':FOCUS}
