import Rhino,System,json,struct
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';state=json.load(open(r+'build-state.json'));plans=json.load(open(r+'edge-plan.json'));meshrows=json.load(open(r+'last-closed.json'));exrows=json.load(open(r+'last-extrusions.json'));stream=open(r+'last-closed.bin','rb');allnew={};checks=[]
for row in meshrows:
 stream.seek(row['offset']);v=struct.unpack('<'+'d'*(row['vertices']*3),stream.read(row['vertices']*24));f=struct.unpack('<'+'i'*(row['triangles']*3),stream.read(row['triangles']*12));m=G.Mesh();m.Vertices.UseDoublePrecisionVertices=True
 for j in range(0,len(v),3):m.Vertices.Add(*v[j:j+3])
 for j in range(0,len(f),3):m.Faces.AddFace(*f[j:j+3])
 m.Vertices.CullUnused();m.UnifyNormals();m.Normals.ComputeNormals();m.Compact();assert m.IsValid and m.IsClosed;allnew.setdefault(row['instance_index'],[]).append((m,row['piece']));checks.append({'source_index':row['source_index'],'closed':True,'type':'Mesh'})
stream.close()
for row in exrows:
 geo=row['geometry'];polys=[geo['coordinates']] if geo['type']=='Polygon' else geo['coordinates'];p=row['piece'];lo=p['zmin'];hi=p['zmax']
 for poly in polys:
  curves=[G.PolylineCurve([G.Point3d(a,b,lo) for a,b in ring]) for ring in poly]
  for b in G.Brep.CreatePlanarBreps(curves,.005) or []:
   for face in b.Faces:
    g=face.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,hi-lo)),True);assert g.IsValid and g.IsSolid
    if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
    allnew.setdefault(row['instance_index'],[]).append((g,p));checks.append({'source_index':row['source_index'],'closed':True,'type':'Brep'})
for idx,new in allnew.items():
 row=plans[idx];o=doc.Objects.FindId(System.Guid(row['original_id']));ids=[]
 for g,p in new:
  a=o.Attributes.Duplicate();a.ObjectId=System.Guid.Empty;a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer
  for k,v in {'AIRun':'south-facade-edge-20261112','AIRole':'facade_slab_edge','AIFloor':p['floor'],'SlabSupportZ_mm':str(p['slab_z']),'PreviousFacadeId':row['original_id'],'EdgeShiftXY_mm':str(p['shift_xy']),'TrimFallback':'prismatic_or_manifold_cap'}.items():a.SetUserString(k,v)
  sid=doc.Objects.Add(g,a);assert sid!=System.Guid.Empty;ids.append(str(sid))
 assert doc.Objects.Delete(o.Id,True);state['done'].append(idx);state['removed_ids'].append(row['original_id']);state['created_ids'].extend(ids);state['results'].append({'source_index':row['source_index'],'created':ids,'last_fallback':True})
state['failures']=[x for x in state['failures'] if x['instance_index'] not in allnew];assert not state['failures'] and len(state['done'])==1640;json.dump(state,open(r+'build-state.json','w'),indent=2);json.dump(checks,open(r+'last-fallback-checks.json','w'),indent=2);result={'done':len(state['done']),'created':len(state['created_ids']),'removed':len(state['removed_ids']),'closed_fallback_pieces':len(checks)}
