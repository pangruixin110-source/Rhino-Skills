import Rhino,System,json,subprocess
from pathlib import Path
R=Path('.//artifacts/south-sports-dorm-20261202')
W=R/'revision3';G=Rhino.Geometry;D=doc
assert Path(D.Path)==W/'review-v9.3dm'
report=json.loads((W/'build-report.json').read_text())
previous=json.loads((R/'revision2/build-report.json').read_text())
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
wall=next(x['id'] for x in report['walls'] if x['floor']=='6F')
slab=next(x['ids'][0] for x in previous['slabs'] if x['floor']=='6F')
roof=report['roof']['id']
snap('6F-阳台墙随降板.png','Perspective',[wall,slab],[wall,slab])
snap('6F-阳台墙与屋面收口.png','Perspective',[wall,slab,roof],[wall,slab,roof])
result=out
