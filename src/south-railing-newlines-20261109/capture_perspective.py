VIEW='perspective'
import Rhino,System,json
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');st=json.loads((out/'build-state.json').read_text());ids=st['ids'];view=next(v for v in doc.Views if v.ActiveViewport.Name==('Top' if VIEW=='top' else 'Perspective'));doc.Views.ActiveView=view
doc.Objects.UnselectAll()
for id in ids:doc.Objects.FindId(Guid(id)).Select(True)
selected=len(list(doc.Objects.GetSelectedObjects(False,False)))
if selected!=len(ids):raise Exception('Selection mismatch')
box=rg.BoundingBox.Empty
for id in ids:box.Union(doc.Objects.FindId(Guid(id)).Geometry.GetBoundingBox(True))
center=box.Center
if VIEW=='perspective':
 view.ActiveViewport.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False)
 ex=rg.Vector3d(.991,-.133,0);normal=rg.Vector3d(.133,.991,0);camera=center+normal*30000+rg.Vector3d(10000,0,14000);view.ActiveViewport.SetCameraLocations(center,camera)
elif VIEW=='top':view.ActiveViewport.SetProjection(Rhino.Display.DefinedViewportProjection.Top,'Top',False)
else:
 view.ActiveViewport.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False);center=rg.Point3d(305500,-1600,-1600);view.ActiveViewport.SetCameraLocations(center,center+rg.Vector3d(3500,-6000,2500))
view.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
if VIEW!='detail':
 if not Rhino.RhinoApp.RunScript('_Zoom _Selected',False):raise Exception('Zoom selected failed')
else:
 doc.Objects.UnselectAll();view.ActiveViewport.ZoomBoundingBox(rg.BoundingBox(center-rg.Vector3d(1800,650,800),center+rg.Vector3d(1800,650,800)))
doc.Views.Redraw();result={'view':VIEW,'selected':len(list(doc.Objects.GetSelectedObjects(False,False))),'capture':Rhino.RhinoApp.RunScript('_-ViewCaptureToClipboard _Width=2000 _Height=1100 _Enter',False)}
