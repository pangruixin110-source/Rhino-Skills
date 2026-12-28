import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';W='.//artifacts/south-dorm-fix-20261123/';P=json.load(open(R+'wall-plan.json'));faces=[]
def cv(r,z):return G.PolylineCurve([G.Point3d(p[0],p[1],z)for p in r])
for c in P['components']:
 for lv in c['levels']:
  for p in lv['polygons']:
   for ring in [p['outer']]+p.get('holes',[]):
    for seg in cv(ring,lv['z0']).DuplicateSegments():
     if seg.GetLength()>.001:faces.append(G.Surface.CreateExtrusion(seg,G.Vector3d(0,0,lv['z1']-lv['z0'])).ToBrep())
 for cap in c['caps']:
  for p in cap['polygons']:
   bs=G.Brep.CreatePlanarBreps([cv(r,cap['z'])for r in [p['outer']]+p.get('holes',[])],.01);assert bs;faces.extend(bs)
bs=G.Brep.JoinBreps(faces,.02);assert bs and len(bs)==1
b=bs[0];before=b.Faces.Count;merged=b.MergeCoplanarFaces(.01)
if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
v=G.VolumeMassProperties.Compute(b,True,False,False,False).Volume;assert b.IsSolid and b.IsValid and all(ff.IsPlanar(.01)for ff in b.Faces);assert abs(v-P['expected_wall_volume'])<max(1,P['expected_wall_volume']*1e-6)
f=Rhino.FileIO.File3dm();a=Rhino.DocObjects.ObjectAttributes();f.Objects.AddBrep(b,a);assert f.Write(W+'wall-prototype.3dm',8)
result={'faces_before':before,'faces_after':b.Faces.Count,'merged':merged,'solid':b.IsSolid,'volume':v,'expected':P['expected_wall_volume'],'planar':sum(ff.IsPlanar(.01)for ff in b.Faces)};json.dump(result,open(W+'wall-test.json','w'),indent=2)
