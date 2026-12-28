import Rhino,System,json,os
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';f=Rhino.FileIO.File3dm.Read(R+'base.3dm');meta=json.load(open(R+'baseline-objects.json'));rows=[r for r in meta if r['users'].get('AIRole')in['slab_finish_200','slab_structure_100']and r['users'].get('AIFloor')!='RF'and '宿舍'not in r['layer']];lookup={str(o.Attributes.ObjectId):o for o in f.Objects};border=Rhino.FileIO.File3dm();layer=Rhino.DocObjects.Layer();layer.Name='DupFaceBorder-XY-audit';border.Layers.Add(layer);audit=[];temp=[];selected=[o.Id for o in doc.Objects.GetSelectedObjects(False,False)];original_ids={o.Id for o in doc.Objects};doc.Objects.UnselectAll()
try:
 for r in rows:
  if r['users']['AIRole']!='slab_finish_200':continue
  b=lookup[r['id']].Geometry;zt=b.GetBoundingBox(True).Max.Z;faces=[face for face in b.Faces if face.IsPlanar(.01)and abs(face.GetBoundingBox(True).Min.Z-zt)<.01 and abs(face.GetBoundingBox(True).Max.Z-zt)<.01]
  for fi,face in enumerate(faces):
   sid=doc.Objects.AddBrep(face.DuplicateFace(False));temp.append(sid);doc.Objects.FindId(sid).Select(True);before={o.Id for o in doc.Objects};assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_DupFaceBorder _Enter',False);added=[o for o in doc.Objects if o.Id not in before];temp.extend(o.Id for o in added);assert added and all(isinstance(o.Geometry,G.Curve)for o in added)
   for o in added:
    c=o.Geometry.DuplicateCurve();c.Transform(G.Transform.Translation(0,0,-zt));a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.SetUserString('SourceSlab',r['id']);a.SetUserString('Floor',r['users']['AIFloor']);a.SetUserString('FaceIndex',str(fi));border.Objects.AddCurve(c,a)
   audit.append({'source':r['id'],'floor':r['users']['AIFloor'],'face':fi,'loops':face.Loops.Count,'curves':len(added),'top':zt,'alignment_xy':'identity; existing slab footprint retained exactly'})
   doc.Objects.UnselectAll()
   for q in [sid]+[o.Id for o in added]:assert doc.Objects.Delete(q,True);temp.remove(q)
finally:
 for q in temp:doc.Objects.Delete(q,True)
 doc.Objects.UnselectAll()
 for sid in selected:
  o=doc.Objects.FindId(sid)
  if o:o.Select(True)
assert {o.Id for o in doc.Objects}==original_ids;assert border.Write(R+'DupFaceBorder-楼板边界核对.3dm',8)
zonefile=Rhino.FileIO.File3dm.Read('.//artifacts/south-dorm-20261123/宿舍分区及洞口切体-最终.3dm');zone=next(iter(zonefile.Objects)).Geometry;changes=[]
def vol(b):return abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)
for r in rows:
 o=lookup[r['id']];b=o.Geometry.DuplicateBrep();a=o.Attributes.Duplicate();fl=a.GetUserString('AIFloor');role=a.GetUserString('AIRole');bb=b.GetBoundingBox(True);resultbs=[]
 if fl=='3F':
  if role=='slab_structure_100':resultbs=list(G.Brep.CreateBooleanIntersection(b,zone,.01)or[])
  else:
   low=G.BoundingBox(G.Point3d(bb.Min.X-1000,bb.Min.Y-1000,bb.Min.Z-1),G.Point3d(bb.Max.X+1000,bb.Max.Y+1000,bb.Max.Z-120)).ToBrep();cutters=G.Brep.CreateBooleanDifference(low,zone,.01);assert cutters;resultbs=list(G.Brep.CreateBooleanDifference([b],cutters,.01)or[]);assert resultbs
 elif role=='slab_finish_200':
  xf=G.Transform.Identity;xf.M22=120/(bb.Max.Z-bb.Min.Z);xf.M23=bb.Max.Z*(1-xf.M22);assert b.Transform(xf);resultbs=[b]
 oldvolume=vol(o.Geometry);assert f.Objects.Delete(a.ObjectId);ids=[]
 for i,g in enumerate(resultbs):
  assert g.IsValid and g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True);aa=a.Duplicate();aa.ObjectId=a.ObjectId if i==0 else System.Guid.NewGuid();aa.WireDensity=-1;aa.SetUserString('SlabThicknessRevision','20261125-ordinary120-roof300-dorm-unchanged');aa.SetUserString('PreviousSlabRole',role)
  if fl=='3F':aa.SetUserString('Thickness','Teaching120; Dormitory300 total; continuous top preserved');aa.SetUserString('AIRole','slab_solid_120_shared'if role=='slab_finish_200'else'slab_structure_100_dorm_shared')
  else:aa.SetUserString('Thickness','120');aa.SetUserString('AIRole','slab_solid_120')
  aa.Name=fl+'-楼板-'+aa.GetUserString('AIRole');f.Objects.AddBrep(g,aa);ids.append(str(aa.ObjectId))
 changes.append({'old_id':r['id'],'floor':fl,'old_role':role,'new_ids':ids,'old_volume':oldvolume,'new_volume':sum(vol(g)for g in resultbs),'old_top':bb.Max.Z,'old_bottom':bb.Min.Z})
path=R+'slabs-updated.3dm';assert not os.path.exists(path);assert f.Write(path,8);json.dump({'path':path,'dupfaceborder':audit,'changes':changes,'temporary_objects_removed':{o.Id for o in doc.Objects}==original_ids},open(R+'slab-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'slabs_modified':len(changes),'dupfaceborder_faces':len(audit),'temporary_objects_removed':True}
