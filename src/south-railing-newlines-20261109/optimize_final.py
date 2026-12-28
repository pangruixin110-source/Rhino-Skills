import Rhino,System,json,math
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109')
def tube(c,r,n,tolerance,reference):
 pc=c.ToPolyline(tolerance,math.radians(30),0.,2000.);ok,pp=pc.TryGetPolyline()
 if not ok:raise Exception('Polyline approximation failed')
 ps=list(pp);clean=[ps[0]]
 for p in ps[1:]:
  if p.DistanceTo(clean[-1])>1e-7:clean.append(p)
 ps=clean;mesh=rg.Mesh();us=[];vs=[];dev=0.
 for i,p in enumerate(ps):
  if i==0:t=ps[1]-ps[0]
  elif i==len(ps)-1:t=ps[-1]-ps[-2]
  else:
   a=ps[i]-ps[i-1];b=ps[i+1]-ps[i];a.Unitize();b.Unitize();t=a+b
  t.Unitize();u=rg.Vector3d(reference);u=u-t*rg.Vector3d.Multiply(u,t)
  if not u.Unitize():u=rg.Vector3d.CrossProduct(t,rg.Vector3d.ZAxis);u.Unitize()
  v=rg.Vector3d.CrossProduct(t,u);v.Unitize()
  for k in range(n):mesh.Vertices.Add(p+u*(r*math.cos(2*math.pi*k/n))+v*(r*math.sin(2*math.pi*k/n)))
 for i in range(len(ps)-1):
  for k in range(n):a=i*n+k;b=i*n+(k+1)%n;mesh.Faces.AddFace(a,b,b+n,a+n)
 first=mesh.Vertices.Add(ps[0]);last=mesh.Vertices.Add(ps[-1])
 for k in range(n):mesh.Faces.AddFace(first,(k+1)%n,k);mesh.Faces.AddFace(last,(len(ps)-1)*n+k,(len(ps)-1)*n+(k+1)%n)
 mesh.Normals.ComputeNormals();mesh.UnifyNormals();mesh.Compact()
 if mesh.SolidOrientation()<0:mesh.Flip(True,True,True)
 if not mesh.IsValid or not mesh.IsClosed:raise Exception('Tube mesh invalid/open')
 # Dense comparison of exact centreline with approximating polyline.
 for i in range(301):
  p=c.PointAtNormalizedLength(i/300.);ok,t=pc.ClosestPoint(p);dev=max(dev,p.DistanceTo(pc.PointAt(t)))
 return mesh,dev,len(ps)

f=Rhino.FileIO.File3dm.Read(str(out/'轻量版中心线核验.3dm'));opt=json.loads((out/'optimization.json').read_text());mf=Rhino.FileIO.File3dm();mf.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;faces=0;tris=0;maxdev=0.;details=[]
for o in f.Objects:
 c=o.Geometry;r=float(o.Attributes.GetUserString('original_radius_mm'));n=6 if r==5 else 10;mesh,dev,nrings=tube(c,r,n,1.5,rg.Vector3d(.9936,-.1126,0))
 mf.Objects.AddMesh(mesh,o.Attributes.Duplicate());faces+=mesh.Faces.Count;tris+=mesh.Faces.TriangleCount+2*mesh.Faces.QuadCount;maxdev=max(maxdev,dev)
file=out/'20261109-栏杆-SU优化版-局部坐标.3dm'
if file.exists():raise Exception('Target exists')
mf.Write(str(file),8)
opt.update(final_local_mesh_path=str(file),final_faces=faces,final_triangles=tris,final_centerline_max_sample_deviation_mm=maxdev,final_curve_tolerance_mm=1.5,final_small_pipe_sides=6,final_handrail_sides=10,final_max_radial_chord_error_mm=max(5*(1-math.cos(math.pi/6)),10*(1-math.cos(math.pi/10))),final_bytes=file.stat().st_size)
(out/'optimization.json').write_text(json.dumps(opt,ensure_ascii=False,indent=2));result=opt
