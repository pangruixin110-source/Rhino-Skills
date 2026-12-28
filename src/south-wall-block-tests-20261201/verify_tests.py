from pathlib import Path
exec((Path('.//artifacts/south-wall-block-tests-20261201/test.py').read_text()).split('# Test A:')[0])
old={str(o.Attributes.ObjectId):o for o in F.Objects};results=[]
for report_name in ['wall-test.json','block-test.json','heavy-block-test.json']:
 J=json.loads((W/report_name).read_text());B=Rhino.FileIO.File3dm.Read(J['file']['path']);new={str(o.Attributes.ObjectId):o for o in B.Objects};assert old.keys()<=new.keys();changed=set(J['replaced'])if report_name=='wall-test.json'else{m['id']for fam in J['reused_families']for m in fam['instances']};defs={str(d.Id):d for d in B.AllInstanceDefinitions};members={m['id']:fam for fam in J.get('reused_families',[])for m in fam['instances']};same=0;personal=0;expanded=0;maxd=0;placement_samples=0;parameterization_different=0
 for sid,o in old.items():
  n=new[sid];a=o.Attributes;b=n.Attributes;assert str(F.AllLayers.FindIndex(a.LayerIndex).Id)==str(B.AllLayers.FindIndex(b.LayerIndex).Id)
  for p in a.GetType().GetProperties():
   if not p.CanRead or p.GetIndexParameters().Length or p.Name=='UserData':continue
   assert str(p.GetValue(a))==str(p.GetValue(b)),(report_name,sid,p.Name)
  assert list(a.GetGroupList()or[])==list(b.GetGroupList()or[])
  assert {k:a.GetUserString(k)for k in a.GetUserStrings().AllKeys}=={k:b.GetUserString(k)for k in b.GetUserStrings().AllKeys}
  if sid not in changed:assert o.Geometry.DataCRC(0)==n.Geometry.DataCRC(0),(report_name,sid,'unexpected geometry');same+=1
  elif report_name!='wall-test.json':
   inst=n.Geometry;assert isinstance(inst,G.InstanceReferenceGeometry);definition=defs[str(inst.ParentIdefId)];ids=list(definition.GetObjectIds());assert len(ids)==1;g=B.Objects.FindId(ids[0]).Geometry.Duplicate();assert g.Transform(inst.Xform);a0,b0=brep(o.Geometry),brep(g);assert invariants(a0,b0),(report_name,sid,'placed invariants')
   if not a0.IsDuplicate(b0,.001):
    ok,d,nchecks=surface_checks(a0,b0);assert ok,(report_name,sid,'placed shape deviation',d);maxd=max(maxd,d);placement_samples+=nchecks;parameterization_different+=1
   expanded+=1
  if F.AllLayers.FindIndex(a.LayerIndex).FullPath.startswith('本人建模'):assert sid not in changed;personal+=1
 assert {str(l.Id):(l.FullPath,l.Color.ToArgb(),l.IsVisible,l.IsLocked)for l in F.Layers}=={str(l.Id):(l.FullPath,l.Color.ToArgb(),l.IsVisible,l.IsLocked)for l in B.Layers}
 assert {str(g.Id):g.Name for g in F.AllGroups}=={str(g.Id):g.Name for g in B.AllGroups}
 for d in F.AllInstanceDefinitions:assert [str(x)for x in d.GetObjectIds()]==[str(x)for x in defs[str(d.Id)].GetObjectIds()]
 R={'test':report_name,'passed':True,'bytes':J['file']['bytes'],'saved_bytes':A['bytes']-J['file']['bytes'],'saved_percent':100*(1-J['file']['bytes']/A['bytes']),'changed_original':len(changed),'unchanged_original':same,'personal_unchanged':personal,'scene_instances_expanded_verified':expanded,'placement_surface_checks':placement_samples,'placement_max_deviation':maxd,'parameterization_changed_but_shape_checked':parameterization_different,'new_definition_members':len(new)-len(old),'original_group_membership_preserved':True,'original_layer_and_attribute_preserved':True};results.append(R)
# Prototype wall material/air-side sampling, independent of its area and volume checks.
P=json.loads((W/'planar-probe.json').read_text());a=F.Objects.FindId(System.Guid(P['source_id'])).Geometry;b=next(iter(Rhino.FileIO.File3dm.Read(P['prototype']['path']).Objects)).Geometry;samples=0
for f in a.Faces:
 du,dv=f.Domain(0),f.Domain(1)
 for uu,vv in [(.25,.25),(.5,.5),(.75,.75)]:
  u,v=du.ParameterAt(uu),dv.ParameterAt(vv)
  if f.IsPointOnFace(u,v)==G.PointFaceRelation.Exterior:continue
  p=f.PointAt(u,v);normal=f.NormalAt(u,v);normal.Unitize()
  for sign in [-1,1]:
   q=p+normal*sign;assert a.IsPointInside(q,.00001,True)==b.IsPointInside(q,.00001,True),(f.FaceIndex,uu,vv,sign);samples+=1
P['material_air_samples_passed']=samples;(W/'planar-probe.json').write_text(json.dumps(P,ensure_ascii=False,indent=2));(W/'qa.json').write_text(json.dumps({'passed':True,'tests':results,'prototype_air_material_checks':samples,'formal_source_sha256_unchanged':hashlib.sha256(Path(source).read_bytes()).hexdigest()==A['sha256']},ensure_ascii=False,indent=2));print({'tests':results,'air_material_checks':samples})
