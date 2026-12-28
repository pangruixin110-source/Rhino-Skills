import Rhino,System,json,subprocess
from pathlib import Path
R=Path('.//artifacts/south-sports-dorm-20261202')
W=R/'revision2';G=Rhino.Geometry;D=doc
assert Path(D.Path)==W/'review-v9.3dm'
report=json.loads((W/'build-report.json').read_text())
sport=json.loads((R/'sports-report.json').read_text())
dorm=json.loads((R/'dorm-report.json').read_text())
s=Rhino.DocObjects.ObjectEnumeratorSettings();s.NormalObjects=True;s.HiddenObjects=True;s.LockedObjects=True
initial=[o.Id for o in D.Objects.GetObjectList(s) if not o.IsInstanceDefinitionGeometry and not o.IsHidden and not o.IsLocked]
views={v.ActiveViewport.Name:v for v in D.Views}
out=[]
def snap(title,view,context,zoom):
 visible={System.Guid(i) for i in context}
 chosen={System.Guid(i) for i in zoom}
 hidden=[];D.Objects.UnselectAll()
 try:
  for sid in initial:
   if sid not in visible and D.Objects.Hide(sid,True):hidden.append(sid)
  v=views[view];D.Views.ActiveView=v;vp=v.ActiveViewport
  vp.SetProjection(getattr(Rhino.Display.DefinedViewportProjection,view),view,False)
  vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
  bb=G.BoundingBox.Empty
  for sid in chosen:
   o=D.Objects.FindId(sid);assert o and o.Select(True)>0,sid
   bb.Union(o.Geometry.GetBoundingBox(True))
  assert len(list(D.Objects.GetSelectedObjects(False,False)))==len(chosen)
  if view=='Perspective':
   d=G.Vector3d(.27,-1,.56);d.Unitize()
   vp.SetCameraLocations(bb.Center,bb.Center+d*bb.Diagonal.Length*2)
  assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
  D.Objects.UnselectAll();D.Views.Redraw()
  assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False)
  path=W/title
  subprocess.run(['/usr/bin/swift',str(Path.home()/'.codex/skills/rhino-operation/scripts/clipboard_png.swift'),str(path)],check=True,timeout=30,capture_output=True)
  out.append(str(path))
 finally:
  for sid in hidden:assert D.Objects.Show(sid,True)
  D.Objects.UnselectAll();D.Views.Redraw()
for fl in ["2F"]:
 mark=[o['id'] for o in report['new'] if o['floor']==fl and o['role']=='sports_marking_band']
 ctx=[o['id'] for o in report['new'] if o['floor']==fl and o['role']=='sports_slab_region']
 ctx += [o['id'] for o in sport['new'] if o['floor']==fl and o['role'] in ('sports_finish_region','sports_finish_remainder')]
 if fl=='2F':
  ctx += [str(o.Id) for o in D.Objects.GetObjectList(s) if o.Attributes.GetUserString('AIRole') in ('running_track_finish','sports_lane_paint')]
 snap(fl+'-运动场双线标线.png','Top',ctx+mark,mark)
s=[sid for x in report['slabs'] if x['floor']=='4F' for sid in x['ids']]
ctx=[o['id'] for o in dorm['new'] if o['id'] not in report['removed'] and o['floor']=='4F' and o['role'] in ('wall_solid','furniture','window_simple','door_solid')]
ctx += [o['id'] for o in report['new'] if o['floor']=='4F' and o['role'] in ('furniture','dorm_ac_block')]
snap('4F-宿舍南侧连续楼板.png','Perspective',s+ctx,s)
(W/'captures.json').write_text(json.dumps(out,ensure_ascii=False))
result=out
