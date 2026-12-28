import Rhino,System,json,subprocess
from pathlib import Path
w=Path('.//artifacts/south-mcp-production-20261209')
d=__rhino_doc__
assert Path(d.Path)==w/'capture-view-v9.3dm',d.Path
t=json.loads((w/'merge-report.json').read_text());e=json.loads((w/'extra-final-report.json').read_text())
candidates=t['walls']+[t['slab']['id']]+[p['id'] for p in e['new']]
G=Rhino.Geometry
ids=[];bb=G.BoundingBox.Empty
for key in candidates:
 o=d.Objects.FindId(System.Guid(key))
 assert o,key
 if not isinstance(o.Geometry,(G.Brep,G.Extrusion,G.Surface)):continue
 if o.IsHidden or not d.Layers[o.Attributes.LayerIndex].IsVisible:continue
 ids.append(key);bb.Union(o.Geometry.GetBoundingBox(True))
assert ids and bb.IsValid
out=[]
views={v.ActiveViewport.Name:v for v in d.Views}
for mode in ['Top','Perspective']:
 d.Objects.UnselectAll()
 v=views[mode];d.Views.ActiveView=v;vp=v.ActiveViewport
 vp.SetProjection(getattr(Rhino.Display.DefinedViewportProjection,mode),mode,False)
 vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
 for key in ids:
  o=d.Objects.FindId(System.Guid(key))
  o.Select(True)
 n=len(list(d.Objects.GetSelectedObjects(False,False)))
 assert n==len(ids),(mode,n,len(ids))
 if mode=='Perspective':
  vec=G.Vector3d(-.67,1,.9);vec.Unitize()
  vp.SetCameraLocations(bb.Center,bb.Center+vec*bb.Diagonal.Length*2)
 assert Rhino.RhinoApp.RunScript(d.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
 d.Views.Redraw()
 assert Rhino.RhinoApp.RunScript(d.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False)
 path=w/(mode+'-选中新建曲面.png')
 subprocess.run(['/usr/bin/swift',str(Path.home()/'.codex/skills/rhino-operation/scripts/clipboard_png.swift'),str(path)],check=True,timeout=30,capture_output=True)
 out.append(dict(mode=mode,path=str(path),selected=n))
(w/'capture-receipt.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False))
