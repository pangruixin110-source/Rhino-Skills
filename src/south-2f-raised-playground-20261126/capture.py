import Rhino,System,json,math
from pathlib import Path
D=__rhino_doc__;W=Path('.//artifacts/south-2f-raised-playground-20261126');J=json.loads((W/'final-report.json').read_text());J['added'] += [{'id':sid,'role':'sports_surface','floor':'2F'}for sid in J['translated_playground']];group=shot.get('floor');selected=shot.get('selected',True);ids=[]
D.Objects.UnselectAll()
for x in J['added']:
 if x['role']=='stair_handrail_path':continue
 o=D.Objects.FindId(System.Guid(x['id']));assert o
 if (group and x['floor']!=group)or(shot.get('roles')and x['role']not in shot['roles']):D.Objects.Hide(o.Id,True);continue
 D.Objects.Show(o.Id,True);o=D.Objects.FindId(o.Id);o.Select(True);ids.append(o.Id)
assert len(list(D.Objects.GetSelectedObjects(False,False)))==len(ids)
view=next((v for v in D.Views if v.ActiveViewport.Name==shot['view']),D.Views.ActiveView);D.Views.ActiveView=view;vp=view.ActiveViewport
if shot['view']=='Top':vp.SetProjection(Rhino.Display.DefinedViewportProjection.Top,'Top',False)
else:
 vp.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False);bb=Rhino.Geometry.BoundingBox.Empty
 for sid in ids:bb.Union(D.Objects.FindId(sid).Geometry.GetBoundingBox(True))
 c=bb.Center;v=Rhino.Geometry.Vector3d(1,-1,.8)if not shot.get('under')else Rhino.Geometry.Vector3d(1,-1,-.4);v.Unitize();vp.SetCameraLocations(c,c+v*bb.Diagonal.Length*2)
mode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');vp.DisplayMode=mode;assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
if not selected:D.Objects.UnselectAll()
D.Views.Redraw();ok=Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False);assert ok
print({'shot':shot,'selected':len(ids),'capture':ok})
