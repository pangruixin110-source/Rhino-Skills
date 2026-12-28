import Rhino,System,json,struct
from System.Drawing import Color
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';state=json.load(open(r+'build-state.json'));plans=json.load(open(r+'edge-plan.json'));fallback=json.load(open(r+'fallback.json'));stream=open(r+'fallback.bin','rb');remaining=[];checks=[]
for failure in state['failures']:
 idx=failure['instance_index'];plan=plans[idx];o=doc.Objects.FindId(System.Guid(plan['original_id']));original=o.InstanceDefinition.GetObjects()[0].Geometry;closed=original.IsSolid if isinstance(original,G.Brep) else original.IsClosed;new=[];stats=[]
 for row in [x for x in fallback if x['instance_index']==idx]:
  stream.seek(row['offset']);v=struct.unpack('<'+'d'*(row['vertices']*3),stream.read(row['vertices']*24));f=struct.unpack('<'+'i'*(row['triangles']*3),stream.read(row['triangles']*12));m=G.Mesh();m.Vertices.UseDoublePrecisionVertices=True
  for j in range(0,len(v),3):m.Vertices.Add(*v[j:j+3])
  for j in range(0,len(f),3):m.Faces.AddFace(*f[j:j+3])
  m.Vertices.CombineIdentical(True,True);m.Faces.CullDegenerateFaces();m.Vertices.CullUnused();m.UnifyNormals();m.Normals.ComputeNormals();m.Compact();b=G.Brep.CreateFromMesh(m,True)
  if b:
   b.MergeCoplanarFaces(.005,.001)
   if closed and not b.IsSolid:
    cap=b.CapPlanarHoles(.005)
    if cap:b=cap
  geom=b if b and b.IsValid and (not closed or b.IsSolid) else m
  valid=geom.IsValid;solid=geom.IsSolid if isinstance(geom,G.Brep) else geom.IsClosed;stats.append({'source_index':plan['source_index'],'piece_index':row['piece_index'],'valid':valid,'closed_required':closed,'solid':solid,'type':str(geom.ObjectType)})
  if not valid or (closed and not solid):continue
  p=row['piece'];a=o.Attributes.Duplicate();a.ObjectId=System.Guid.Empty;a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer;a.SetUserString('AIRun','south-facade-edge-20261112');a.SetUserString('AIRole','facade_slab_edge');a.SetUserString('AIFloor',p['floor']);a.SetUserString('SlabSupportZ_mm',str(p['slab_z']));a.SetUserString('PreviousFacadeId',plan['original_id']);a.SetUserString('EdgeShiftXY_mm',str(p['shift_xy']));a.SetUserString('TrimFallback','triangle_prism_clip_planar_cap');new.append((geom,a))
 checks.extend(stats)
 if len(new)!=len(stats) or not new:remaining.append(failure);continue
 ids=[]
 for g,a in new:ids.append(str(doc.Objects.Add(g,a)))
 doc.Objects.Delete(o.Id,True);state['created_ids'].extend(ids);state['removed_ids'].append(plan['original_id']);state['done'].append(idx);state['results'].append({'source_index':plan['source_index'],'created':ids,'fallback':stats})
stream.close();json.dump(state['failures'],open(r+'native-failures-resolved-history.json','w'),indent=2);state['failures']=remaining;json.dump(state,open(r+'build-state.json','w'),indent=2);json.dump(checks,open(r+'fallback-checks.json','w'),indent=2);result={'done':len(state['done']),'created':len(state['created_ids']),'remaining':remaining,'checks':checks}
