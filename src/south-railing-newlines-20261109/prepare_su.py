import Rhino,System,json,math
from pathlib import Path
from System.Drawing import Color
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');opt=json.loads((out/'optimization.json').read_text());st=json.loads((out/'build-state.json').read_text());p=st['paths'][0];f=Rhino.FileIO.File3dm.Read(opt['final_local_mesh_path']);origin=rg.Point3d(*opt['local_origin_original_xyz']);start=rg.Point3d(*p['start_point'])-origin;end=rg.Point3d(*p['end_point'])-origin;ex=end-start;ex.Z=0;ex.Unitize();local=Rhino.FileIO.File3dm();original=Rhino.FileIO.File3dm();local.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;original.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;combined=rg.Mesh();allmeshes=[]
for o in f.Objects:
 m=o.Geometry.DuplicateMesh();m.Vertices.UseDoublePrecisionVertices=True
 if o.Attributes.GetUserString('role')=='SU轻量扶手':
  for pt,n in [(rg.Point3d(start),-ex),(rg.Point3d(end),ex)]:
   plane=rg.Plane(pt,n)
   if max(plane.DistanceTo(rg.Point3d(v)) for v in m.Vertices)>.001:
    pieces=list(m.Split(plane));keep=[q for q in pieces if sum(plane.DistanceTo(rg.Point3d(v)) for v in q.Vertices)/q.Vertices.Count<0]
    if len(keep)!=1:raise Exception('Mesh terminal clipping failed')
    source=keep[0];m=rg.Mesh();m.Vertices.UseDoublePrecisionVertices=True;lookup={};mapping={}
    for vi in range(source.Vertices.Count):
     vv=source.Vertices.Point3dAt(vi);key=(round(vv.X,3),round(vv.Y,3),round(vv.Z,3))
     if key not in lookup:lookup[key]=m.Vertices.Add(*key)
     mapping[vi]=lookup[key]
    for face in source.Faces:
     idxs=[mapping[face.A],mapping[face.B],mapping[face.C]]+([mapping[face.D]] if face.IsQuad else []);clean=[]
     for ii in idxs:
      if ii not in clean:clean.append(ii)
     if len(clean)==3:m.Faces.AddFace(*clean)
     elif len(clean)==4:m.Faces.AddFace(*clean)
    m.Faces.CullDegenerateFaces();m.Vertices.CullUnused();m.FillHoles();m.Normals.ComputeNormals();m.UnifyNormals()

 m.Weld(math.radians(80));m.Compact()
 if not m.IsValid or not m.IsClosed:raise Exception('Optimized mesh open or invalid '+str(o.Attributes.GetUserString('role'))+' closed='+str(m.IsClosed)+' valid='+str(m.IsValid)+' log='+str(m.IsValidWithLog()))
 local.Objects.AddMesh(m,o.Attributes);mo=m.DuplicateMesh();mo.Vertices.UseDoublePrecisionVertices=True;mo.Transform(rg.Transform.Translation(origin.X,origin.Y,origin.Z));original.Objects.AddMesh(mo,o.Attributes);combined.Append(m);allmeshes.append(m)
localpath=out/'20261109-栏杆-SU导入-局部坐标.3dm';originalpath=out/'20261109-栏杆-SU导入-原坐标.3dm'
for path,model in [(localpath,local),(originalpath,original)]:
 if path.exists():raise Exception('File exists')
 if not model.Write(str(path),8):raise Exception('Mesh save failed')
 check=Rhino.FileIO.File3dm.Read(str(path))
 if len(list(check.Objects))!=st['count'] or not all(o.Geometry.IsValid and o.Geometry.IsClosed for o in check.Objects):raise Exception('Mesh readback failed')
li=next((l.Index for l in doc.Layers if l.FullPath=='SU轻量导出临时'),None)
if li is None:
 l=Rhino.DocObjects.Layer();l.Name='SU轻量导出临时';l.Color=Color.White;li=doc.Layers.Add(l)
at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=li;at.Name='SU低面数栏杆';at.SetUserString('role','temporary-su-export');id=doc.Objects.AddMesh(combined,at)
opt.update(final_local_mesh_path=str(localpath),final_original_mesh_path=str(originalpath),final_faces=sum(m.Faces.Count for m in allmeshes),final_triangles=sum(m.Faces.TriangleCount+2*m.Faces.QuadCount for m in allmeshes),final_bytes=localpath.stat().st_size,final_original_bytes=originalpath.stat().st_size,all_final_meshes_closed_valid=True,export_mesh_id=str(id),final_selected_mesh_objects=1)
(out/'optimization.json').write_text(json.dumps(opt,ensure_ascii=False,indent=2));result={'local_path':str(localpath),'original_path':str(originalpath),'faces':opt['final_faces'],'triangles':opt['final_triangles'],'local_bytes':opt['final_bytes'],'original_bytes':opt['final_original_bytes'],'export_mesh_id':str(id),'mesh_split_doc':str(rg.Mesh.Split.__doc__)}
