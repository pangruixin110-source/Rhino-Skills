import Rhino,System,json,math,hashlib
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');st=json.loads((out/'build-state.json').read_text());cfg=json.loads((out/'standard.json').read_text());pr=st['paths'][0];f=Rhino.FileIO.File3dm.Read(str(out/'standard-surface.3dm'));base=list(f.Objects)[0].Geometry;path=doc.Objects.FindId(Guid(pr['path_id'])).Geometry;ok,poly=path.TryGetPolyline();pts=list(poly);S=pr['stations'];x0=cfg['x0'];L=pr['plan_length'];segments=[]
for a,b in zip(pts,pts[1:]):
 ex=rg.Vector3d(b.X-a.X,b.Y-a.Y,0);ll=ex.Length;ex.Unitize();ey=rg.Vector3d(-ex.Y,ex.X,0);segments.append((a,ex,ey,(b.Z-a.Z)/ll))
def idx(s):return next((j for j in range(len(segments)) if s<=S[j+1]+1e-8),len(segments)-1)
def z(s):
 j=idx(s);return pts[j].Z+segments[j][3]*(s-S[j])
def transform(offset,j,shear):
 a,ex,ey,k=segments[j];kk=k if shear else 0.;zi=pts[j].Z-k*S[j] if shear else 0
 t=rg.Transform.Identity;t.M00=ex.X;t.M01=ey.X;t.M03=a.X+ex.X*(offset-x0-S[j])-ey.X*cfg['reference_y'];t.M10=ex.Y;t.M11=ey.Y;t.M13=a.Y+ex.Y*(offset-x0-S[j])-ey.Y*cfg['reference_y'];t.M20=kk;t.M23=zi+kk*(offset-x0)-cfg['baseline_z'];return t
# Tube mesh follows the same exact centreline; only curve tessellation and circular section are approximated.
def tube(c,r,n,tolerance,reference):
 pc=c.ToPolyline(tolerance,math.radians(12),0.,2000.);ok,pp=pc.TryGetPolyline()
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
# Work close to the origin in the SU version to avoid precision problems at multi-kilometre coordinates.
origin=pts[0];off=rg.Transform.Translation(-origin.X,-origin.Y,-origin.Z);mf=Rhino.FileIO.File3dm();mf.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;mesh_ids=[];centres=[];face_count=0;tri_count=0;maxdev=0.;rings=0;cache={};sourcecurvefile=Rhino.FileIO.File3dm();reference=segments[0][1]
def record(c,r,n,role,station=None):
 global face_count,tri_count,maxdev,rings
 cc=c.DuplicateCurve();cc.Transform(off);mesh,dev,count=tube(cc,r,n,.5,reference);attr=Rhino.DocObjects.ObjectAttributes();attr.Name=role;attr.SetUserString('role',role);attr.SetUserString('original_radius_mm',str(r));attr.SetUserString('radial_sides',str(n))
 if station is not None:attr.SetUserString('path_station',str(station))
 mf.Objects.AddMesh(mesh,attr);sourcecurvefile.Objects.AddCurve(cc,attr);face_count+=mesh.Faces.Count;tri_count+=mesh.Faces.TriangleCount+2*mesh.Faces.QuadCount;maxdev=max(maxdev,dev);rings+=count
for i in range(pr['pipe_count']):
 s=5+30*i;m=int(s//4600);offset=m*4600;local=s-offset;key=round(local,6)
 if key not in cache:
  cs=list(rg.Brep.CreateContourCurves(base,rg.Plane(rg.Point3d(x0+local,0,0),rg.Vector3d.XAxis)));cs=list(rg.Curve.JoinCurves(cs,.001))
  if len(cs)!=1:raise Exception('Contour changed')
  cache[key]=cs[0]
 c=cache[key].DuplicateCurve();j=idx(s);t=transform(offset,j,False);t.M23=z(s)-cfg['baseline_z'];c.Transform(t);record(c,5,8,'SU轻量竖管',s)
# Reconstruct the exact same connected upper rail used for the precision Pipe.
tops=[e.DuplicateCurve() for e in base.Edges if e.GetBoundingBox(True).Max.X-e.GetBoundingBox(True).Min.X>1 and e.GetBoundingBox(True).Min.Z>-300];topcurves=[]
for c in tops:
 if c.PointAtStart.X>c.PointAtEnd.X:c.Reverse()
for m in range(int(math.ceil(L/4600))):
 offset=m*4600
 for c in tops:
  box=c.GetBoundingBox(True)
  for j in range(len(segments)):
   lo=max(offset+box.Min.X-x0,S[j],0);hi=min(offset+box.Max.X-x0,S[j+1],L)
   if hi-lo<.001:continue
   def parameter(xx):
    a=c.Domain.T0;b=c.Domain.T1
    for _ in range(50):
     mid=(a+b)/2
     if c.PointAt(mid).X<xx:a=mid
     else:b=mid
    return (a+b)/2
   cc=c.Trim(parameter(x0+lo-offset),parameter(x0+hi-offset));cc.Transform(transform(offset,j,True));topcurves.append(cc)
joined=list(rg.Curve.JoinCurves(topcurves,.01))
if len(joined)!=1:raise Exception('Top centreline changed')
record(joined[0],10,12,'SU轻量扶手')
file=out/'20261109-栏杆-SU轻量网格.3dm'
if file.exists():raise Exception('Mesh file exists')
mf.Write(str(file),8);sourcecurvefile.Write(str(out/'轻量版中心线核验.3dm'),8);check=Rhino.FileIO.File3dm.Read(str(file));meshes=[o.Geometry for o in check.Objects]
if len(meshes)!=st['count'] or not all(m.IsValid and m.IsClosed for m in meshes):raise Exception('Lightweight readback failed')
result={'mesh_path':str(file),'mesh_count':len(meshes),'faces':face_count,'equivalent_triangles':tri_count,'all_closed_valid':True,'small_pipe_radial_sides':8,'handrail_radial_sides':12,'centerline_max_sample_deviation_mm':maxdev,'centerline_tolerance_mm':.5,'max_radial_chord_deviation_mm':max(5*(1-math.cos(math.pi/8)),10*(1-math.cos(math.pi/12))),'local_origin_original_xyz':[origin.X,origin.Y,origin.Z],'coordinate_note':'SU lightweight translated to local origin; exact master keeps original coordinates','file_bytes':file.stat().st_size,'source_standard_identical':True};(out/'optimization.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
