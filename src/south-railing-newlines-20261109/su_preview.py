import Rhino,System,json
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');opt=json.loads((out/'optimization.json').read_text());mesh=doc.Objects.FindId(Guid(opt['export_mesh_id']));view=next(v for v in doc.Views if v.ActiveViewport.Name=='Perspective');doc.Views.ActiveView=view;doc.Objects.UnselectAll();mesh.Select(True);Rhino.RhinoApp.RunScript('_Zoom _Selected',False)
c=rg.Point3d(4500,-500,400);view.ActiveViewport.SetCameraLocations(c,c+rg.Vector3d(3500,-6000,2500));view.ActiveViewport.ZoomBoundingBox(rg.BoundingBox(c-rg.Vector3d(1800,700,850),c+rg.Vector3d(1800,700,850)));view.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');doc.Objects.UnselectAll();doc.Views.Redraw();result={'capture':Rhino.RhinoApp.RunScript('_-ViewCaptureToClipboard _Width=1800 _Height=1000 _Enter',False)}
