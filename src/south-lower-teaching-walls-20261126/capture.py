import Rhino,System,json
from pathlib import Path
D=__rhino_doc__;W=Path('.//artifacts/south-lower-teaching-walls-20261126');J=json.loads((W/'final-report.json').read_text());ids=set(J['new_ids']+J['changed_existing_walls']);s=Rhino.DocObjects.ObjectEnumeratorSettings();s.HiddenObjects=True;s.LockedObjects=True
for o in list(D.Objects.GetObjectList(s)):
 if str(o.Id)not in ids and not o.IsHidden and not o.IsLocked:D.Objects.Hide(o.Id,True)
D.Objects.UnselectAll();selected=[]
for sid in ids:
 o=D.Objects.FindId(System.Guid(sid));assert o;D.Objects.Show(o.Id,True);o=D.Objects.FindId(o.Id);o.Select(True);selected.append(o.Id)
assert len(list(D.Objects.GetSelectedObjects(False,False)))==len(ids)
v=next((v for v in D.Views if v.ActiveViewport.Name==shot['view']),D.Views.ActiveView);D.Views.ActiveView=v;vp=v.ActiveViewport
if shot['view']=='Top':vp.SetProjection(Rhino.Display.DefinedViewportProjection.Top,'Top',False)
else:
 vp.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False);bb=Rhino.Geometry.BoundingBox.Empty
 for sid in selected:bb.Union(D.Objects.FindId(sid).Geometry.GetBoundingBox(True))
 c=bb.Center;d=Rhino.Geometry.Vector3d(1,-1,1);d.Unitize();vp.SetCameraLocations(c,c+d*bb.Diagonal.Length*2)
vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
if shot.get('detail'):
 bb=Rhino.Geometry.BoundingBox(Rhino.Geometry.Point3d(79500,87500,0),Rhino.Geometry.Point3d(101700,104500,8600));vp.ZoomBoundingBox(bb)
if not shot.get('selected',True):D.Objects.UnselectAll()
D.Views.Redraw();assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False);print({'view':shot['view'],'selected':len(ids)})
