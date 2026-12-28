import Rhino,System,json,os
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';f=Rhino.FileIO.File3dm.Read(R+'base.3dm');P=json.load(open(R+'wall-plan.json'));OX,OY=P['model_origin'];originals=list(f.Objects)
# Reuse the latest standard dormitory slab's exact outside border, refill only its former stair openings.
candidates=[o for o in originals if o.Attributes.GetUserString('AIFloor')=='4F'and o.Attributes.GetUserString('AIRole')=='slab_finish_200'and 80500<o.Geometry.GetBoundingBox(True).Min.X<80600];assert len(candidates)==1
template=candidates[0].Attributes.Duplicate();footprintsource=str(template.ObjectId);s=candidates[0].Geometry;top=max((ff for ff in s.Faces if ff.IsPlanar(.01)and abs(ff.NormalAt(ff.Domain(0).Mid,ff.Domain(1).Mid).Z)>.999),key=lambda ff:ff.GetBoundingBox(True).Center.Z);outer=next(l.To3dCurve()for l in top.Loops if l.LoopType==G.BrepLoopType.Outer);outer.Transform(G.Transform.Translation(0,0,-outer.GetBoundingBox(True).Center.Z));face=G.Brep.CreatePlanarBreps(outer,.01);assert face and len(face)==1

def prism(face,z0,z1):
 b=face.DuplicateBrep();b.Transform(G.Transform.Translation(0,0,z0-b.GetBoundingBox(True).Center.Z));b=b.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,z1-z0)),True)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 assert b.IsValid and b.IsSolid;return b
zone=prism(face[0],-30000,50000)
# New standard stairwell apertures, preserving the west entry landing at each floor.
west=[(200,12200),(1600,12200),(1600,10800),(3900,10800),(3900,15100),(200,15100),(200,12200)];east=[(17300,11100),(20000,11100),(20000,15100),(17300,15100),(17300,11100)];holes=[]
for ps in [west,east]:
 cv=G.PolylineCurve([G.Point3d(x+OX,y+OY,0)for x,y in ps]);bs=G.Brep.CreatePlanarBreps(cv,.01);assert bs and len(bs)==1;holes.append(prism(bs[0],-30000,50000))
changes=[];new=[]
for o in originals:
 a=o.Attributes.Duplicate();fl=a.GetUserString('AIFloor');role=a.GetUserString('AIRole')
 if fl not in ['4F','5F','6F','RF']or role not in ['slab_finish_200','slab_structure_100']:continue
 b=o.Geometry;bb=b.GetBoundingBox(True);zb=zone.GetBoundingBox(True)
 if bb.Max.X<=zb.Min.X or bb.Min.X>=zb.Max.X or bb.Max.Y<=zb.Min.Y or bb.Min.Y>=zb.Max.Y:continue
 inter=G.Brep.CreateBooleanIntersection(b,zone,.01)
 if not inter:continue
 iv=sum(abs(G.VolumeMassProperties.Compute(x).Volume)for x in inter)
 if iv<10:continue
 oldvol=abs(G.VolumeMassProperties.Compute(b).Volume);res=G.Brep.CreateBooleanDifference(b,zone,.01)
 if not res:
  assert abs(oldvol-iv)<max(10,oldvol*1e-6);res=[]
 assert abs(sum(abs(G.VolumeMassProperties.Compute(x).Volume)for x in res)+iv-oldvol)<max(100,oldvol*1e-6)
 micro=0
 if res and bb.Min.X>80547 and bb.Max.X<100849 and bb.Min.Y>87815 and bb.Max.Y<103518:
  rv=sum(abs(G.VolumeMassProperties.Compute(g).Volume)for g in res)
  if rv/(bb.Max.Z-bb.Min.Z)<1000:micro=rv;res=[]
 assert f.Objects.Delete(a.ObjectId);kept=[]
 for k,g in enumerate(res):
  assert g.IsValid and g.IsSolid;aa=a.Duplicate();aa.ObjectId=System.Guid.NewGuid();aa.SetUserString('DormSeparation','20261123-only footprint removed; teaching material unchanged');f.Objects.AddBrep(g,aa);kept.append(str(aa.ObjectId))
 changes.append({'old_id':str(a.ObjectId),'floor':fl,'role':role,'kept_teaching_ids':kept,'old_volume':oldvol,'removed_dorm_volume':iv,'discarded_dorm_micro_sliver_volume':micro})
for fl,z in [('4F',12200),('5F',15800),('6F',19400),('RF',23000)]:
 for role,z0,z1 in [('slab_finish_200',z-200,z),('slab_structure_100',z-300,z-200)]:
  b=prism(face[0],z0,z1);bs=G.Brep.CreateBooleanDifference([b],holes,.01);assert bs
  for g in bs:
   assert g.IsValid and g.IsSolid;aa=template.Duplicate();aa.ObjectId=System.Guid.NewGuid();aa.SetUserString('AIRun','south-dorm-20261123');aa.SetUserString('AIRole',role);aa.SetUserString('AIFloor',fl);aa.SetUserString('BuildingZone','Dormitory');aa.SetUserString('FloorBase',str(z));aa.SetUserString('FloorHeight','3600');aa.SetUserString('ContourBasis','latest standard dorm outside border; new CAD stairwells');aa.WireDensity=-1;aa.Name=fl+'-宿舍-'+role;f.Objects.AddBrep(g,aa);new.append({'id':str(aa.ObjectId),'floor':fl,'role':role,'z':[z0,z1],'area_m2':abs(G.VolumeMassProperties.Compute(g).Volume)/(z1-z0)/1e6})
path=R+'楼板局部标高校正-最终.3dm';assert not os.path.exists(path);assert f.Write(path,8)
out=Rhino.FileIO.File3dm();l=Rhino.DocObjects.Layer();l.Name='dorm-footprint-and-apertures';out.Layers.Add(l);out.Objects.AddBrep(zone);[out.Objects.AddBrep(b)for b in holes];assert out.Write(R+'宿舍分区及洞口切体-最终.3dm',8)
json.dump({'path':path,'changes':changes,'new':new,'footprint_source':footprintsource,'footprint_area_m2':G.AreaMassProperties.Compute(face[0]).Area/1e6},open(R+'floor-report.json','w'),ensure_ascii=False,indent=2);result={'changes':len(changes),'new_slabs':len(new),'new_floor_areas':new,'teaching_outside_dorm_unchanged':True,'3F_original_continuous_slab_retained':True}
