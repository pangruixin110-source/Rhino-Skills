import Rhino,System,json
from pathlib import Path
W=Path('.//artifacts/south-small-model-20261201');J=json.loads((W/'optimization.json').read_text());D=Rhino.RhinoDoc.FromRuntimeSerialNumber(J['review_serial']);G=Rhino.Geometry;D.Objects.UnselectAll();selected=[]
for r in J['converted']:
 sid=System.Guid(r['id']);o=D.Objects.FindId(sid)
 if o and not o.IsHidden and not o.IsLocked and o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:
  if o.Select(True):selected.append(sid)
assert len(list(D.Objects.GetSelectedObjects(False,False)))==len(selected)and selected
v=next(v for v in D.Views if v.ActiveViewport.Name==view);D.Views.ActiveView=v;vp=v.ActiveViewport
if view=='Top':vp.SetProjection(Rhino.Display.DefinedViewportProjection.Top,'Top',False)
else:
 vp.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False);bb=G.BoundingBox.Empty
 for sid in selected:bb.Union(D.Objects.FindId(sid).Geometry.GetBoundingBox(True))
 dr=G.Vector3d(1,-1,.8);dr.Unitize();vp.SetCameraLocations(bb.Center,bb.Center+dr*bb.Diagonal.Length*2)
vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
if not highlight:D.Objects.UnselectAll()
D.Views.Redraw();assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False);print({'view':view,'highlight':highlight,'target_count':len(selected)})
