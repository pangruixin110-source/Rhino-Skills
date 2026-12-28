import Rhino,System,json,subprocess
from pathlib import Path
W=Path('.//artifacts/south-cad-20261208/door-head-rebuild')
assert Path(doc.Path)==W/'coordinated-review-v8.3dm'
m=json.loads((W/'merge-report.json').read_text())
ids=[System.Guid(sid) for sid in m['walls']+[m['slab']['id']]]
G=Rhino.Geometry
views={v.ActiveViewport.Name:v for v in doc.Views}
out=[]
for title,view in [('墙门窗及运动场楼板-Top.png','Top'),('墙门窗及运动场楼板-Perspective.png','Perspective')]:
    doc.Objects.UnselectAll()
    v=views[view];doc.Views.ActiveView=v;vp=v.ActiveViewport
    vp.SetProjection(getattr(Rhino.Display.DefinedViewportProjection,view),view,False)
    vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
    bb=G.BoundingBox.Empty
    for sid in ids:
        o=doc.Objects.FindId(sid)
        assert o and o.Select(True)>0,sid
        bb.Union(o.Geometry.GetBoundingBox(True))
    assert len(list(doc.Objects.GetSelectedObjects(False,False)))==len(ids)
    if view=='Perspective':
        d=G.Vector3d(-.67,1,.9);d.Unitize()
        vp.SetCameraLocations(bb.Center,bb.Center+d*bb.Diagonal.Length*2)
    assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
    doc.Views.Redraw()
    assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False)
    path=W/title
    subprocess.run(['/usr/bin/swift',str(Path.home()/'.codex/skills/rhino-operation/scripts/clipboard_png.swift'),str(path)],check=True,timeout=30,capture_output=True)
    out.append(str(path))
(W/'screenshots.json').write_text(json.dumps(out,ensure_ascii=False))
result=out
