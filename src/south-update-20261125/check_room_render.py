import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';J=json.load(open(R+'final-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);by={}
for o in f.Objects:
 if o.Attributes.GetUserString('AIRole')=='wall_solid'and o.Attributes.GetUserString('BuildingZone')=='Teaching':by.setdefault(o.Attributes.GetUserString('AIFloor'),[]).append(o.Geometry)
fail=[]
for row in json.load(open(R+'room-probes.json')):
 p=G.Point3d(*row['point']);hits=[b for b in by[row['floor']]if b.IsPointInside(p,.001,True)]
 if hits:fail.append(row)
p=G.Point3d(50000,42000,12280);faces=[]
for b in by['3F']:
 for face in b.Faces:
  bb=face.GetBoundingBox(True)
  if abs(bb.Min.Z-12280)<.01 and abs(bb.Max.Z-12280)<.01 and bb.Contains(p):
   ok,u,v=face.ClosestPoint(p);faces.append({'face_area':G.AreaMassProperties.Compute(face).Area,'loops':face.Loops.Count,'status':str(face.IsPointOnFace(u,v)),'dist':face.PointAt(u,v).DistanceTo(p)})
report={'room_failures':fail,'roof_like_face_probes':faces};json.dump(report,open(R+'room-render-report.json','w'),ensure_ascii=False,indent=2);result=report
