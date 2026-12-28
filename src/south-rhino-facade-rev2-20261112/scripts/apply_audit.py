import Rhino,System,json,struct
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';state=json.load(open(r+'build-state.json'));data=json.load(open(r+'audit-fallback.json'));by={}
for row in data:by.setdefault(row['source_index'],[]).append(row)
s=open(r+'audit-fallback.bin','rb');oldremoved=[];newids=[]
for source,rows in by.items():
 entry=next(x for x in state['results'] if x['source_index']==source);old=entry['created'];o=doc.Objects.FindId(System.Guid(old[0]));assert o;a0=o.Attributes.Duplicate();ids=[]
 for row in rows:
  s.seek(row['offset']);v=struct.unpack('<'+'d'*(row['vertices']*3),s.read(row['vertices']*24));f=struct.unpack('<'+'i'*(row['triangles']*3),s.read(row['triangles']*12));m=G.Mesh();m.Vertices.UseDoublePrecisionVertices=True
  for i in range(0,len(v),3):m.Vertices.Add(*v[i:i+3])
  for i in range(0,len(f),3):m.Faces.AddFace(*f[i:i+3])
  m.Vertices.CombineIdentical(True,True);m.Faces.CullDegenerateFaces();m.Vertices.CullUnused();m.UnifyNormals();m.Normals.ComputeNormals();m.Compact();assert m.IsValid;a=a0.Duplicate();a.ObjectId=System.Guid.Empty;a.SetUserString('TrimFallback','audit_triangle_prism_clip');a.SetUserString('AIFloor',row['piece']['floor']);a.SetUserString('SlabSupportZ_mm',str(row['piece']['slab_z']));sid=doc.Objects.AddMesh(m,a);assert sid!=System.Guid.Empty;ids.append(str(sid))
 for sid in old:assert doc.Objects.Delete(System.Guid(sid),True)
 oldremoved.extend(old);newids.extend(ids);entry['created']=ids;entry['audit_replaced_ids']=old
state['created_ids']=[sid for sid in state['created_ids'] if sid not in oldremoved]+newids;json.dump(state,open(r+'build-state.json','w'),indent=2);result={'replaced':len(oldremoved),'created':len(newids)}
