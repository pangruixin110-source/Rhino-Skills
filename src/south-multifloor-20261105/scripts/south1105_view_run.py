FLOOR='RF'
VIEW='perspective'
SELECT=False
import Rhino,System,json
G=Rhino.Geometry;root='.//artifacts/south-multifloor-20261105/';ids=json.load(open(root+'generated-ids.json',encoding='utf-8'));show=[]
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));want=FLOOR is None or o.Attributes.GetUserString('AIFloor')==FLOOR
 if FLOOR=='6F' and o.Attributes.GetUserString('AIRole') in ['roof_solid','parapet_solid']:want=False
 if want:doc.Objects.Show(o.Id,True);show.append(sid)
 else:doc.Objects.Hide(o.Id,True)
doc.Objects.UnselectAll();box=G.BoundingBox.Empty
for sid in show:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);box.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
if VIEW=='perspective':
 v.ActiveViewport.SetCameraTarget(box.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8 if FLOOR is None else -1.3),True)
z=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(box)
if not SELECT:doc.Objects.UnselectAll()
doc.Views.Redraw();cap=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1800 _Height=1300 _Enter',False)
result={'capture':cap,'zoom':z,'objects':len(show)}
