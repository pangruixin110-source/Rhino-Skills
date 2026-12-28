import Rhino,System,json,os
from System.Collections.Generic import List
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';f=Rhino.FileIO.File3dm.Read(R+'building-updated.3dm');P=json.load(open(R+'grand-plan.json'));H=json.load(open(R+'handrail-report.json'));B=json.load(open(R+'gh-bake-report.json'));basis=P['basis'];xf=G.Transform.Identity;xf.M00=basis['U'][0];xf.M10=basis['U'][1];xf.M01=basis['V'][0];xf.M11=basis['V'][1];xf.M03=basis['O'][0];xf.M13=basis['O'][1];layers={l.FullPath:l.Index for l in f.Layers};added=[];changes=[]
def closed(b):
 assert b.IsValid and b.IsSolid and not b.DuplicateNakedEdgeCurves(True,True)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 return b
# Remove only the new stair's lower tread footprints from the3F slab; the upper landing at8600 remains connected.
cutters=[]
for row in P['tread_regions']:
 if row['top']>=8600:continue
 for p in row['polygons']:
  cvs=[G.PolylineCurve([G.Point3d(x,y,8000)for x,y in q])for q in[p['outer']]+p['holes']];faces=G.Brep.CreatePlanarBreps(cvs,.000001);assert faces
  for face in faces:
   b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,1000)),True);closed(b);assert b.Transform(xf);closed(b);cutters.append(b)
# Cutters may share sides; their individual valid solids are applied sequentially only to intersecting3F objects.
for o in list(f.Objects):
 a=o.Attributes.Duplicate()
 if a.GetUserString('AIFloor')!='3F'or a.GetUserString('AIRole')not in['slab_solid_120_shared','slab_structure_100_dorm_shared']:continue
 original=o.Geometry.DuplicateBrep();current=[original];removed=0
 for c in cutters:
  cb=c.GetBoundingBox(True);nextbs=[]
  for b in current:
   bb=b.GetBoundingBox(True)
   if bb.Max.X<=cb.Min.X or bb.Min.X>=cb.Max.X or bb.Max.Y<=cb.Min.Y or bb.Min.Y>=cb.Max.Y:nextbs.append(b);continue
   inter=G.Brep.CreateBooleanIntersection(b,c,.001)
   iv=sum(abs(G.VolumeMassProperties.Compute(g,True,False,False,False).Volume)for g in inter or[])
   if iv<.01:nextbs.append(b);continue
   res=G.Brep.CreateBooleanDifference(b,c,.001);assert res,('3F slab subtraction',str(a.ObjectId));nextbs.extend(closed(g)for g in res);removed+=iv
  current=nextbs
 if removed:
  oldv=abs(G.VolumeMassProperties.Compute(original,True,False,False,False).Volume);newv=sum(abs(G.VolumeMassProperties.Compute(g,True,False,False,False).Volume)for g in current);assert abs(oldv-newv-removed)<max(1,oldv*1e-6);assert f.Objects.Delete(a.ObjectId);ids=[]
  for k,b in enumerate(current):
   aa=a.Duplicate();aa.ObjectId=a.ObjectId if k==0 else System.Guid.NewGuid();aa.SetUserString('NewGrandStairOpening','UID174; only footprints with top below8600; old apertures retained');f.Objects.AddBrep(b,aa);ids.append(str(aa.ObjectId))
  changes.append({'old_id':str(a.ObjectId),'new_ids':ids,'removed_volume':removed,'old_volume':oldv,'new_volume':newv})
for filename,defaultlayer in [('grand-stair-parts.3dm','AI建模::建-楼梯'),('扶手扫略-过程件.3dm','AI建模::扶手'),('GH栏杆烘焙-接头修顺.3dm','AI建模::扶手栏杆')]:
 parts=Rhino.FileIO.File3dm.Read(R+filename);assert parts
 for o in parts.Objects:
  a=o.Attributes.Duplicate();a.LayerIndex=layers[defaultlayer];a.SetUserString('BuildingZone','Teaching');a.SetUserString('SourceCADMailUID','174');a.SetUserString('AIRun','south-update-20261125-mail174');f.Objects.Add(o.Geometry.Duplicate(),a);added.append({'id':str(a.ObjectId),'role':a.GetUserString('AIRole'),'layer':defaultlayer})
f.Strings.SetString('最新更新','20261125 UID174；教学楼墙门窗、普通楼板120/屋面300、2F操场至3F大台阶舞台5712及扶手栏杆；宿舍和本人建模不动')
path=R+'20261125-教学楼墙门窗楼板及操场大台阶-第1次修改.3dm';assert not os.path.exists(path);assert f.Write(path,8);json.dump({'path':path,'added':added,'slab_opening_changes':changes},open(R+'grand-merge-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'added':len(added),'slab_opening_changes':changes}
