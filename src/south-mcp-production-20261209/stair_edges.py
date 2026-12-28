import Rhino,json
from pathlib import Path
G=Rhino.Geometry
w=Path('.//artifacts/south-mcp-production-20261209')
f=Rhino.FileIO.File3dm.Read(str(w/'teaching-stage-v8.3dm'))
out=[]
for o in f.Objects:
 a=o.Attributes;l=f.Layers[a.LayerIndex].FullPath;r=a.GetUserString('AIRole')
 if not(l=='AI建模::建-楼梯' or (l.startswith('AI建模::楼梯重建::楼梯::') and r in ('stair_body','stair_solid','stair_tread_finish'))):continue
 g=o.Geometry
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 if not isinstance(g,G.Brep):continue
 lines=[]
 for e in g.Edges:
  c=e.DuplicateCurve()
  bb=c.GetBoundingBox(True)
  if bb.Max.Z-bb.Min.Z>.02 or c.GetLength()<300:continue
  ok,pl=c.TryGetPolyline()
  if not ok:pl=[c.PointAtNormalizedLength(i/20) for i in range(21)]
  lines.append(dict(z=round(bb.Center.Z,3),xy=[[p.X,p.Y] for p in pl]))
 out.append(dict(id=str(a.ObjectId),name=a.Name,role=r,layer=l,floor=a.GetUserString('AIFloor'),upper=a.GetUserString('StairUpperFloor'),source_floor=a.GetUserString('SourceDrawingFloor'),core=a.GetUserString('StairCore') or a.GetUserString('StairAssembly'),local=a.GetUserString('LocalStair'),lines=lines))
(w/'stair-edges.json').write_text(json.dumps(out,ensure_ascii=False))
print(len(out))
