import Rhino,System,json,struct
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-20261112/';rows=[];stream=open(r+'target-geometry.bin','wb');points=[]
for row in json.load(open(r+'baseline.json',encoding='utf-8')):
 if not row['run']:continue
 o=doc.Objects.FindId(System.Guid(row['id']));g=o.Geometry;mesh=G.Mesh()
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 if isinstance(g,G.Brep):
  for m in G.Mesh.CreateFromBrep(g,G.MeshingParameters.FastRenderMesh) or []:mesh.Append(m)
 elif isinstance(g,G.Mesh):mesh.Append(g)
 else:continue
 mesh.Faces.ConvertQuadsToTriangles();offset=stream.tell()
 for v in mesh.Vertices:stream.write(struct.pack('<ddd',v.X,v.Y,v.Z))
 for f in mesh.Faces:stream.write(struct.pack('<iii',f.A,f.B,f.C))
 row.update(offset=offset,vertices=mesh.Vertices.Count,triangles=mesh.Faces.Count);rows.append(row)
stream.close();json.dump(rows,open(r+'target-meshes.json','w',encoding='utf-8'),ensure_ascii=False);result={'meshes':len(rows),'bytes':stream.tell() if not stream.closed else System.IO.FileInfo(r+'target-geometry.bin').Length}
