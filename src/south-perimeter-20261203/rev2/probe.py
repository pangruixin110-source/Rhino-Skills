from pathlib import Path
import json,hashlib,collections
import Rhino,System
from System.Drawing import Color
W=Path('.//artifacts/south-perimeter-20261203')
R=W/'rev2'
publication=json.loads((W/'publication.json').read_text())
base=Path(publication['path'])
assert hashlib.sha256(base.read_bytes()).hexdigest()==publication['sha256']
assert Path(doc.Path)==base
plan=json.loads((R/'lines.json').read_text())
G=Rhino.Geometry
f=Rhino.FileIO.File3dm.Read(str(base))
mesh=f.Objects.FindId(System.Guid(plan['mesh'])).Geometry
l=Rhino.DocObjects.Layer()
face=mesh.Faces[0]
q=G.Point3d(*plan['lines'][0]['a'])
ok,u,v=face.ClosestPoint(q)
result=dict(vertices=[str(v.Location) for v in face.DuplicateFace(False).Vertices],uv=[u,v],pt=str(face.PointAt(u,v)),rel=str(face.IsPointOnFace(u,v)),expected=str(q),plane=str(face.TryGetPlane(.01)))
