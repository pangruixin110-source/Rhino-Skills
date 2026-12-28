import Rhino,System,json
from System import Guid
from pathlib import Path
out=Path('.//artifacts/south-railing-20261106')
ids=['dd73fe9a-d077-400c-aff4-db7d87892006','31f[private]','d8e65cf0-1a1e-4bb4-8d07-c161a39e0384','18e57c4f-aa56-40b4-9eeb-5537a8b56ce6']
cs=[doc.Objects.FindId(Guid(i)).Geometry.DuplicateCurve() for i in ids]
for c in cs:
 if c.PointAtStart.X>c.PointAtEnd.X:c.Reverse()
bs=Rhino.Geometry.Brep.CreateFromLoft(cs,Rhino.Geometry.Point3d.Unset,Rhino.Geometry.Point3d.Unset,Rhino.Geometry.LoftType.Normal,False)
rows=[]
for b in bs:
 for e in b.Edges:
  box=e.GetBoundingBox(True);rows.append({'length':e.GetLength(),'bbox':[[box.Min.X,box.Min.Y,box.Min.Z],[box.Max.X,box.Max.Y,box.Max.Z]]})
radius=[]
for o in doc.Objects:
 if isinstance(o.Geometry,Rhino.Geometry.Brep):
  for f in o.Geometry.Faces:
   ok,cyl=f.TryGetCylinder(.01)
   if ok:radius.append(cyl.Radius)
result={'loft_count':len(bs),'faces':[b.Faces.Count for b in bs],'edges':rows,'cylinder_radii':radius[:20],'sweep_api':str(Rhino.Geometry.SweepTwoRail.PerformSweep.__doc__),'pipe_api':str(Rhino.Geometry.Brep.CreatePipe.__doc__)}
(out/'probe.json').write_text(json.dumps(result,indent=2))
