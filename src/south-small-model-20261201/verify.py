import Rhino,System,json,hashlib
from pathlib import Path
from collections import Counter
W=Path('.//artifacts/south-small-model-20261201');J=json.loads((W/'optimization.json').read_text());A=Rhino.FileIO.File3dm.Read(J['source']);B=Rhino.FileIO.File3dm.Read(J['path']);old={str(o.Attributes.ObjectId):o for o in A.Objects};new={str(o.Attributes.ObjectId):o for o in B.Objects};assert old.keys()==new.keys();changed={r['id']for r in J['converted']};issues=[];bbox_cache=[];personal=0;normalization=[];types=Counter()
for sid,o in old.items():
 n=new[sid];a=o.Attributes.Duplicate();b=n.Attributes.Duplicate();oldlayer=A.AllLayers.FindIndex(a.LayerIndex);newlayer=B.AllLayers.FindIndex(b.LayerIndex);assert oldlayer.Id==newlayer.Id,(sid,'layer');a.LayerIndex=b.LayerIndex
 for p in a.GetType().GetProperties():
  if not p.CanRead or p.GetIndexParameters().Length or p.Name=='UserData':continue
  if str(p.GetValue(a))!=str(p.GetValue(b)):issues.append({'id':sid,'attribute':p.Name,'before':str(p.GetValue(a)),'after':str(p.GetValue(b))})
 assert {str(A.AllGroups.FindIndex(i).Id)for i in a.GetGroupList()or[]}=={str(B.AllGroups.FindIndex(i).Id)for i in b.GetGroupList()or[]},(sid,'groups');assert {k:a.GetUserString(k)for k in a.GetUserStrings().AllKeys}=={k:b.GetUserString(k)for k in b.GetUserStrings().AllKeys},(sid,'userstrings');types[n.Geometry.GetType().Name]+=1
 if sid in changed:assert isinstance(n.Geometry,Rhino.Geometry.Extrusion)and n.Geometry.IsValid
 else:
  if o.Geometry.DataCRC(0)!=n.Geometry.DataCRC(0):
   assert isinstance(o.Geometry,Rhino.Geometry.InstanceReferenceGeometry)and isinstance(n.Geometry,Rhino.Geometry.InstanceReferenceGeometry),(sid,'unexpected shape change')
   assert o.Geometry.ParentIdefId==n.Geometry.ParentIdefId and str(o.Geometry.Xform)==str(n.Geometry.Xform),(sid,'instance transform')
   bb=o.Geometry.GetBoundingBox(True);bc=n.Geometry.GetBoundingBox(True);assert bb.Min.DistanceTo(bc.Min)<1e-9 and bb.Max.DistanceTo(bc.Max)<1e-9;bbox_cache.append(sid)
 if oldlayer.FullPath.startswith('本人建模'):
  assert sid not in changed and o.Geometry.DataCRC(0)==n.Geometry.DataCRC(0);personal+=1
assert not issues,issues[:8]
assert {str(l.Id):(l.FullPath,l.Color.ToArgb(),l.IsVisible,l.IsLocked)for l in A.Layers}=={str(l.Id):(l.FullPath,l.Color.ToArgb(),l.IsVisible,l.IsLocked)for l in B.Layers},'layers'
def group_map(f,objects):
 table={g.Index:(str(g.Id),g.Name)for g in f.AllGroups};out={sid:(name,set())for sid,name in table.values()}
 for sid,o in objects.items():
  for i in o.Attributes.GetGroupList()or[]:out[table[i][0]][1].add(sid)
 return out
ga=group_map(A,old);gb=group_map(B,new);removed_empty_groups=[{'id':k,'name':v[0]}for k,v in ga.items()if k not in gb and not v[1]];assert {k:v for k,v in ga.items()if v[1]}=={k:v for k,v in gb.items()if v[1]},'group tables';assert all(not v[1]for k,v in ga.items()if k not in gb),'removed active groups'
da={str(d.Id):(d.Name,[str(x)for x in d.GetObjectIds()])for d in A.AllInstanceDefinitions};db={str(d.Id):(d.Name,[str(x)for x in d.GetObjectIds()])for d in B.AllInstanceDefinitions};assert da==db,'definitions'
mesh_faces=0
for o in B.Objects:
 if isinstance(o.Geometry,Rhino.Geometry.Brep):
  for f in o.Geometry.Faces:
   m=f.GetMesh(Rhino.Geometry.MeshType.Render)
   if m:mesh_faces+=m.Faces.Count
assert mesh_faces==0
R={'passed':True,'path':J['path'],'objects':len(new),'converted':len(changed),'unchanged_geometry':len(new)-len(changed),'instance_cached_bbox_normalized':bbox_cache,'personal_unchanged':personal,'attribute_differences':issues,'layers':B.Layers.Count,'groups':B.AllGroups.Count,'removed_empty_groups':removed_empty_groups,'definitions':B.AllInstanceDefinitions.Count,'types':types,'stored_brep_render_mesh_faces':mesh_faces,'bytes':Path(J['path']).stat().st_size,'sha256':hashlib.sha256(Path(J['path']).read_bytes()).hexdigest(),'source_bytes':J['source_bytes'],'reduction_percent':100*(1-Path(J['path']).stat().st_size/J['source_bytes']),'sample_checks':J['bidirectional_sample_checks']};(W/'qa.json').write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding='utf-8');print(R)
