import Rhino,System,json,struct
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';state=json.load(open(r+'build-state.json'));assert len(state['done'])==1640 and not state['failures'];plans=json.load(open(r+'edge-plan.json'));kept={x['original_id']:x for x in plans if not x['needs_geometry_change']};ids=list(kept)+state['created_ids'];rows=[];stream=open(r+'result-geometry.bin','wb');bad=[];colorbad=[]
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));assert o;g=o.Geometry.Duplicate()
 if isinstance(g,G.InstanceReferenceGeometry):
  objs=o.InstanceDefinition.GetObjects();assert len(objs)==1;g=objs[0].Geometry.Duplicate();g.Transform(o.InstanceXform)
 valid=g.IsValid;solid=g.IsSolid if isinstance(g,G.Brep) else g.IsClosed;mesh=G.Mesh()
 if isinstance(g,G.Brep):
  for m in G.Mesh.CreateFromBrep(g,G.MeshingParameters.FastRenderMesh) or []:mesh.Append(m)
 elif isinstance(g,G.Mesh):mesh.Append(g)
 assert mesh.IsValid;mesh.Faces.ConvertQuadsToTriangles();off=stream.tell()
 for v in mesh.Vertices:stream.write(struct.pack('<ddd',v.X,v.Y,v.Z))
 for f in mesh.Faces:stream.write(struct.pack('<iii',f.A,f.B,f.C))
 pieces=kept[sid]['pieces'] if sid in kept else [{'floor':o.Attributes.GetUserString('AIFloor'),'slab_z':float(o.Attributes.GetUserString('SlabSupportZ_mm')),'zmin':g.GetBoundingBox(True).Min.Z,'zmax':g.GetBoundingBox(True).Max.Z}]
 a=o.Attributes
 if a.ColorSource!=Rhino.DocObjects.ObjectColorSource.ColorFromLayer:colorbad.append(sid)
 rows.append({'id':sid,'source_index':a.GetUserString('SourceSUIndex'),'zone':a.GetUserString('BuildingZone'),'valid':valid,'solid':solid,'type':str(g.ObjectType),'pieces':pieces,'offset':off,'vertices':mesh.Vertices.Count,'triangles':mesh.Faces.Count,'crc':o.Geometry.DataCRC(0),'layer':doc.Layers[a.LayerIndex].FullPath})
 if not valid:bad.append(sid)
stream.close();json.dump(rows,open(r+'result-meshes.json','w',encoding='utf-8'),ensure_ascii=False);json.dump(ids,open(r+'final-facade-ids.json','w'));result={'facade_objects':len(ids),'invalid':bad,'color_override_bad':colorbad,'closed':sum(x['solid'] for x in rows),'open':sum(not x['solid'] for x in rows)};assert not bad and not colorbad
