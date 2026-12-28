import Rhino,System,json,hashlib,base64,time
from pathlib import Path
from collections import defaultdict,Counter
W=Path('.//artifacts/south-model-size-audit-20261201')
source=Path('.//南方某小学/20261127-首层至二层弧形楼梯方向纠正-完整模型-第2次修改.3dm')
F=Rhino.FileIO.File3dm.Read(str(source));assert F
G=Rhino.Geometry;opts=Rhino.FileIO.SerializationOptions();opts.WriteRenderMeshes=True;opts.WriteAnalysisMeshes=True;small=Rhino.FileIO.SerializationOptions();small.WriteRenderMeshes=False;small.WriteAnalysisMeshes=False
def size(g,op):
 j=json.loads(g.ToJSON(op));return len(base64.b64decode(j['data']))
rows=[];dup=defaultdict(list)
for i,o in enumerate(F.Objects):
 g=o.Geometry;a=o.Attributes;l=F.AllLayers.FindIndex(a.LayerIndex).FullPath;kind=g.GetType().Name;b=g.GetBoundingBox(True)
 row={'id':str(a.ObjectId),'name':a.Name,'layer':l,'role':a.GetUserString('AIRole')or'','run':a.GetUserString('AIRun')or'','type':kind,'mode':str(a.Mode),'group_count':a.GroupCount,'crc':int(g.DataCRC(0)),'bounds':[list(b.Min),list(b.Max)],'bytes_with_cache':size(g,opts),'bytes_no_cache':size(g,small)}
 if isinstance(g,G.Brep):
  row.update(faces=g.Faces.Count,edges=g.Edges.Count,trims=g.Trims.Count,surfaces=g.Surfaces.Count,solid=g.IsSolid)
  meshfaces=0;meshverts=0
  for face in g.Faces:
   m=face.GetMesh(G.MeshType.Render)
   if m:meshfaces+=m.Faces.Count;meshverts+=m.Vertices.Count
  row.update(render_mesh_faces=meshfaces,render_mesh_vertices=meshverts)
 elif isinstance(g,G.Mesh):row.update(mesh_vertices=g.Vertices.Count,mesh_faces=g.Faces.Count)
 elif isinstance(g,G.InstanceReferenceGeometry):row.update(definition_id=str(g.ParentIdefId))
 rows.append(row);dup[(kind,row['crc'],str(b))].append(row['id'])
 if i%500==0:(W/'progress.json').write_text(json.dumps({'processed':i,'total':F.Objects.Count}),encoding='utf-8')
def aggregate(field):
 groups=defaultdict(lambda:Counter())
 for r in rows:
  d=groups[r[field]];d['objects']+=1
  for k in ['bytes_with_cache','bytes_no_cache','faces','edges','trims','mesh_vertices','mesh_faces','render_mesh_faces','render_mesh_vertices']:d[k]+=r.get(k,0)
 return sorted([{'key':k,**v}for k,v in groups.items()],key=lambda x:-x['bytes_with_cache'])
matches=[];byid={str(o.Attributes.ObjectId):o for o in F.Objects}
for key,ids in dup.items():
 if len(ids)<2:continue
 buckets=defaultdict(list)
 for sid in ids:buckets[hashlib.sha256(byid[sid].Geometry.ToJSON(small).encode()).hexdigest()].append(sid)
 for same in buckets.values():
  if len(same)>1:matches.append(same)
definitions=[{'id':str(d.Id),'name':d.Name,'members':len(d.GetObjectIds())}for d in F.AllInstanceDefinitions]
report={'source':str(source),'file_bytes':source.stat().st_size,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'host':str(Rhino.RhinoApp.Version),'objects':len(rows),'units':str(F.Settings.ModelUnitSystem),'by_layer':aggregate('layer'),'by_type':aggregate('type'),'by_role':aggregate('role'),'by_mode':aggregate('mode'),'top_objects':sorted(rows,key=lambda r:-r['bytes_with_cache'])[:30],'duplicates_exact_geometry':matches,'instance_definitions':definitions,'groups_count':F.AllGroups.Count,'layers_count':F.AllLayers.Count,'geometry_archive_bytes':sum(r['bytes_with_cache']for r in rows),'geometry_archive_no_cache_bytes':sum(r['bytes_no_cache']for r in rows)}
(W/'objects.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8');(W/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print({k:report[k]for k in ['file_bytes','objects','geometry_archive_bytes','geometry_archive_no_cache_bytes','groups_count','layers_count']});print('Top layers',report['by_layer'][:8])
