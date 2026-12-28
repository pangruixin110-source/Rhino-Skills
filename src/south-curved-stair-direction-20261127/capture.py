import Rhino,System,json
from pathlib import Path
W=Path('.//artifacts/south-curved-stair-direction-20261127');J=json.loads((W/'validation.json').read_text());D=Rhino.RhinoDoc.FromRuntimeSerialNumber(J['review_serial']);G=Rhino.Geometry;D.Objects.UnselectAll();ids=[System.Guid(r['id'])for r in J['added']if r['role']!='stair_handrail_path']
for sid in ids:D.Objects.FindId(sid).Select(True)
assert len(list(D.Objects.GetSelectedObjects(False,False)))==52
v=next(v for v in D.Views if v.ActiveViewport.Name==view);D.Views.ActiveView=v;vp=v.ActiveViewport
if view=='Top':vp.SetProjection(Rhino.Display.DefinedViewportProjection.Top,'Top',False)
else:
 vp.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False);bb=G.BoundingBox.Empty
 for sid in ids:bb.Union(D.Objects.FindId(sid).Geometry.GetBoundingBox(True))
 dr=G.Vector3d(1,-1,.8);dr.Unitize();vp.SetCameraLocations(bb.Center,bb.Center+dr*bb.Diagonal.Length*2)
vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
if not selected:D.Objects.UnselectAll()
D.Views.Redraw();assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False);print({'view':view,'selected':selected,'targets':len(ids)})
