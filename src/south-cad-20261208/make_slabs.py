import Rhino,System,json,hashlib
from pathlib import Path
W=Path('.//artifacts/south-cad-20261208')
p=json.loads((W.parent/'south-perimeter-20261203/rev2/publication.json').read_text())
assert hashlib.sha256(Path(p['path']).read_bytes()).hexdigest()==p['sha256']
F=Rhino.FileIO.File3dm.Read(p['path'])
G=Rhino.Geometry
tol=.001
R=[]
def outline(xy,z):
 ps=[G.Point3d(x,y,z) for x,y in xy]
 return G.PolylineCurve(ps)
for row in json.loads((W/'slab-plan.json').read_text()):
 old=F.Objects.FindId(System.Guid(row['old_id']))
 assert F.Layers[old.Attributes.LayerIndex].FullPath=='AI建模::0-楼板线'
 new=[]
 for k,s in enumerate(row['parts']):
  z=row['z']
  curves=[outline(p,z) for p in [s['outer']]+s['holes']]
  faces=G.Brep.CreatePlanarBreps(curves[0],tol)
  assert faces and len(faces)==1,(row['floor'],k)
  planar=faces[0]
  for c in curves[1:]:assert planar.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[c]) is not None
  planar.Compact()
  assert planar.IsValid
  area=G.AreaMassProperties.Compute(planar).Area
  assert abs(area-s['area'])<max(25,area*1e-7),(row['floor'],area,s['area'])
  g=planar.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,-150)),True)
  assert g and g.IsSolid and g.IsValid and not g.DuplicateNakedEdgeCurves(True,True),row['floor']
  if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
  b=g.GetBoundingBox(True)
  assert abs(b.Min.Z-(z-150))<tol and abs(b.Max.Z-z)<tol
  vol=abs(G.VolumeMassProperties.Compute(g).Volume)
  assert abs(vol-area*150)<max(500,vol*1e-7)
  a=old.Attributes.Duplicate();a.ObjectId=System.Guid.NewGuid();a.Name=f'{row["floor"]}-1212121-楼板150-{k+1}'
  a.RemoveFromAllGroups()
  for key,value in dict(AIRun='south-20261208-slab',AIRole='slab_solid_150',Thickness='150',SourceCADMailUID='189',SourceCurveID=row['source_outer']['id']).items():
   a.SetUserString(key,value)
  sid=F.Objects.AddBrep(g,a)
  assert sid!=System.Guid.Empty
  new.append(str(sid))
 assert F.Objects.Delete(old.Attributes.ObjectId)
 R.append(dict(floor=row['floor'],old=row['old_id'],new=new))
out=W/'slab-review-v8.3dm';assert not out.exists() and F.Write(str(out),8)
(W/'slab-build.json').write_text(json.dumps(R,ensure_ascii=False,indent=2))
result=R
