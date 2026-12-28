import Rhino,json,random
G=Rhino.Geometry;W='.//artifacts/south-dorm-fix-20261123/';R='.//artifacts/south-dorm-20261123/';J=json.load(open(W+'build-report.json'));P=json.load(open(R+'wall-plan.json'));f=Rhino.FileIO.File3dm.Read(J['full'])
OX,OY=P['model_origin']
def contains(poly,x,y):
 p=G.Point3d(x,y,0);c=G.PolylineCurve([G.Point3d(a,b,0)for a,b in poly['outer']]);inside=c.Contains(p,G.Plane.WorldXY,.01)==G.PointContainment.Inside
 return inside and not any(G.PolylineCurve([G.Point3d(a,b,0)for a,b in h]).Contains(p,G.Plane.WorldXY,.01)==G.PointContainment.Inside for h in poly.get('holes',[]))
def center(poly):
 c=G.PolylineCurve([G.Point3d(a,b,0)for a,b in poly['outer']]);return G.AreaMassProperties.Compute(c).Centroid
openchecks=0;fail=[]
for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:
 wall=next(o.Geometry for o in f.Objects if o.Attributes.GetUserString('AIRun')=='south-dorm-20261123'and o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')=='wall_solid')
 for di,d in enumerate(P['doors']):
  for poly in d['cut']:
   p=center(poly)
   for dz,expected in [(100,False),(1100,False),(2198,False),(2202,True),(2500,True)]:
    actual=wall.IsPointInside(G.Point3d(p.X+OX,p.Y+OY,z+dz),.01,False);openchecks+=1
    if actual!=expected:fail.append({'floor':fl,'door':di,'type':d['type'],'z':dz,'expected':expected,'actual':actual})
 for wi,poly in enumerate(P['windows']):
  p=center(poly)
  for dz,expected in [(1198,True),(1202,False),(2398,False),(2402,True)]:
   actual=wall.IsPointInside(G.Point3d(p.X+OX,p.Y+OY,z+dz),.01,False);openchecks+=1
   if actual!=expected:fail.append({'floor':fl,'window':wi,'z':dz,'expected':expected,'actual':actual})
# Independent material/room probes at each stage, using local CAD polygons.
rng=random.Random(173);materialchecks=0
for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:
 wall=next(o.Geometry for o in f.Objects if o.Attributes.GetUserString('AIRun')=='south-dorm-20261123'and o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')=='wall_solid')
 for stage in P['levels']:
  dz=(stage['z0']+stage['z1'])/2
  ps=[center(poly)for poly in stage['polygons']]+[G.Point3d(rng.uniform(0,20300),rng.uniform(0,15700),0)for _ in range(100)]
  for p in ps:
   expected=any(contains(poly,p.X,p.Y)for poly in stage['polygons']);actual=wall.IsPointInside(G.Point3d(p.X+OX,p.Y+OY,z+dz),.01,False);materialchecks+=1
   if actual!=expected:fail.append({'floor':fl,'material_probe':[p.X,p.Y,dz],'expected':expected,'actual':actual})

result={'passed':not fail,'door_window_checks':openchecks,'wall_room_checks':materialchecks,'failures':fail};json.dump(result,open(W+'qa-openings.json','w'),ensure_ascii=False,indent=2)
