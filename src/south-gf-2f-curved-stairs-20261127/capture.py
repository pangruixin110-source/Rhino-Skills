import Rhino,System,json,math
from pathlib import Path
D=Rhino.RhinoDoc.FromRuntimeSerialNumber(268435460);W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'final-report.json').read_text());group=shot.get('floor');key=shot.get('key');selected=shot.get('selected',True);ids=[];allnew={r['id']:r for r in J['added']};D.Objects.UnselectAll()
def wants(r):return r['role']!='stair_handrail_path'and(not group or r['floor']==group)and(not key or r['key'].startswith(key))and(not shot.get('stairs_only')or r['role']in['stair_body','stair_solid','stair_tread_finish','stair_side_panel','stair_handrail','stair_guardrail'])
visible_ids={sid for sid,r in allnew.items()if wants(r)}
for o in list(D.Objects):
 if str(o.Id)not in visible_ids and o.Attributes.Mode==Rhino.DocObjects.ObjectMode.Normal:D.Objects.Hide(o.Id,True)
for sid in visible_ids:
 guid=System.Guid(sid);assert D.Objects.FindId(guid);D.Objects.Show(guid,True);o=D.Objects.FindId(guid);o.Select(True);ids.append(guid)
assert ids
assert len(list(D.Objects.GetSelectedObjects(False,False)))==len(ids)
v=next(v for v in D.Views if v.ActiveViewport.Name==shot['view']);D.Views.ActiveView=v;vp=v.ActiveViewport
if shot['view']=='Top':vp.SetProjection(Rhino.Display.DefinedViewportProjection.Top,'Top',False)
else:
 vp.SetProjection(Rhino.Display.DefinedViewportProjection.Perspective,'Perspective',False);bb=Rhino.Geometry.BoundingBox.Empty
 for sid in ids:bb.Union(D.Objects.FindId(sid).Geometry.GetBoundingBox(True))
 c=bb.Center;dr=Rhino.Geometry.Vector3d(*shot.get('direction',[1,-1,.8]));dr.Unitize();vp.SetCameraLocations(c,c+dr*bb.Diagonal.Length*2)
vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded');assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
if not selected:D.Objects.UnselectAll()
D.Views.Redraw();assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False);print({'shot':shot,'selected_count':len(ids)})
