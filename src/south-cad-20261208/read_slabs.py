import Rhino,json
from pathlib import Path
W=Path('.//artifacts/south-cad-20261208')
p=json.loads((W.parent/'south-perimeter-20261203/rev2/publication.json').read_text())
F=Rhino.FileIO.File3dm.Read(p['path'])
G=Rhino.Geometry
rows=[]
for o in F.Objects:
 a=o.Attributes
 if a.LayerIndex not in [6,23]:continue
 g=o.Geometry
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 b=g.GetBoundingBox(True); fs=[]
 for f in g.Faces:
  bb=f.GetBoundingBox(True)
  if abs(bb.Max.Z-bb.Min.Z)>.01 or abs(bb.Max.Z-b.Max.Z)>.01:continue
  loops=[]
  for l in f.Loops:
   c=l.To3dCurve(); ok,ps=c.TryGetPolyline()
   if not ok:ok,ps=c.ToPolyline(.25,.02,0,0).TryGetPolyline()
   assert ok
   loops.append(dict(type=str(l.LoopType),xy=[[p.X,p.Y] for p in ps]))
  fs.append(loops)
 rows.append(dict(id=str(a.ObjectId),floor=a.GetUserString('AIFloor'),name=a.Name,layer=a.LayerIndex,bmin=list(b.Min),bmax=list(b.Max),faces=fs))
(W/'base-slabs.json').write_text(json.dumps(rows,ensure_ascii=False))
result=[(x['floor'],x['name'],len(x['faces']),[len(f) for f in x['faces']],x['bmin'][2],x['bmax'][2]) for x in rows]
