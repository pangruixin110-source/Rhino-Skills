import Rhino,System,json,math
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-20261106')
def curve(i):return doc.Objects.FindId(Guid(i)).Geometry.DuplicateCurve()
def loft(ids):
 cs=[curve(i) for i in ids]
 for c in cs:
  if c.PointAtStart.X>c.PointAtEnd.X:c.Reverse()
 bs=rg.Brep.CreateFromLoft(cs,rg.Point3d.Unset,rg.Point3d.Unset,rg.LoftType.Normal,False)
 if len(bs)!=1 or not bs[0].IsValid:raise Exception('Loft failed')
 return bs[0]
left=loft(['dd73fe9a-d077-400c-aff4-db7d87892006','31f[private]','d8e65cf0-1a1e-4bb4-8d07-c161a39e0384','18e57c4f-aa56-40b4-9eeb-5537a8b56ce6'])
right=loft(['52305007-28ba-4e3e-8396-18876038b18a','27ae0263-dbf4-479c-9a23-9725b5a1c162','92fd3605-41e8-41fc-b2a1-1542b72bf927','4a57f448-6380-400f-bc7b-5b1035110fa7'])
x0=316229.57651835063;xmid=x0+2000;xright=x0+2300
rail1=next(e.DuplicateCurve() for e in left.Edges if abs(e.GetBoundingBox(True).Min.X-xmid)<.01 and abs(e.GetBoundingBox(True).Max.X-xmid)<.01)
rail2=next(e.DuplicateCurve() for e in right.Edges if abs(e.GetBoundingBox(True).Min.X-xright)<.01 and abs(e.GetBoundingBox(True).Max.X-xright)<.01)
for c in [rail1,rail2]:
 if c.PointAtStart.Z>c.PointAtEnd.Z:c.Reverse()
sections=[rg.LineCurve(rail1.PointAtStart,rail2.PointAtStart),rg.LineCurve(rail1.PointAtEnd,rail2.PointAtEnd)]
sw=rg.SweepTwoRail();sw.SweepTolerance=doc.ModelAbsoluteTolerance;sw.AngleToleranceRadians=doc.ModelAngleToleranceRadians
mid=list(sw.PerformSweep(rail1,rail2,sections))
joined=list(rg.Brep.JoinBreps([left,right]+mid,.001))
if len(mid)!=1 or len(joined)!=1 or not joined[0].IsValid:raise Exception('Sweep/Join failed')
b=joined[0];test=rg.Brep.CreateContourCurves(b,rg.Plane(rg.Point3d(x0+2150,0,0),rg.Vector3d.XAxis))
f=Rhino.FileIO.File3dm();f.Objects.AddBrep(b,Rhino.DocObjects.ObjectAttributes());f.Write(str(out/'standard-surface.3dm'),8)
result={'standard_faces':b.Faces.Count,'standard_joined_count':len(joined),'standard_valid':b.IsValid,'standard_solid':b.IsSolid,'middle_contour_count':len(test),'x0':x0,'length':4300,'baseline_z':-1160,'reference_y':-11526.764138265435,'pitch':30,'pipe_radius':5,'handrail_radius':10,'path_id':'0d490f10-960e-4f5e-8f9b-ae25183e40d6'}
(out/'standard.json').write_text(json.dumps(result,indent=2))
