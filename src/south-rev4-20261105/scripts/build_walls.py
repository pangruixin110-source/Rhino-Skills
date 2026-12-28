import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';p=json.load(open(r+'update-plan.json'));file=Rhino.FileIO.File3dm();file.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;l=Rhino.DocObjects.Layer();l.Name='parts';file.Layers.Add(l);counts={}
def cv(ps,z):return G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps])
def ext(poly,z,h):
 fs=G.Brep.CreatePlanarBreps([cv(poly['outer'],z)]+[cv(q,z) for q in poly['holes']],.01)
 if not fs:raise Exception('No planar face')
 out=[]
 for face in fs:
  b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,h)),True)
  if not b.IsValid or not b.IsSolid:raise Exception('invalid extrusion')
  out.append(b)
 return out
def add(b,f,role,layer,zone='Dormitory'):
 a=Rhino.DocObjects.ObjectAttributes();a.SetUserString('AIRun','south-rev4-20261105');a.SetUserString('AIRole',role);a.SetUserString('AIFloor',f);a.SetUserString('BuildingZone',zone);a.SetUserString('TargetSourceLayer',layer);a.SetUserString('AIRevision','4');file.Objects.AddBrep(b,a);counts[role]=counts.get(role,0)+1
for f,d in p['floors'].items():
 for comp in d['walls']:
  stages=[]
  for lev in comp['levels']:
   for poly in lev['polygons']:stages.extend(ext(poly,d['z']+lev['z0'],lev['z1']-lev['z0']))
  # All stages valid before optional merge; fallback keeps separate closed stages.
  joined=G.Brep.CreateBooleanUnion(stages,.01) if len(stages)>1 else stages
  bodies=list(joined) if joined and all(b.IsValid and b.IsSolid for b in joined) else stages
  expected=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in stages);actual=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in bodies)
  if abs(actual-expected)>max(1,expected*1e-6):bodies=stages
  for b in bodies:add(b,f,'wall_solid','建-墙-砖')
 for zone,polys,z in [('Dormitory',d['slab_dorm'],d['z']),('Teaching',d['slab_rest'],d['old_z'])]:
  for poly in polys:
   for role,off,h in [('slab_finish_200',0,-200),('slab_structure_100',-200,-100)]:
    for b in ext(poly,z+off,h):add(b,f,role,'0-楼板线',zone)
 for door in d['sliding']:
  for poly in door['leaves']:
   for b in ext(poly,d['z'],2200):
    a=Rhino.DocObjects.ObjectAttributes();a.SetUserString('AIRun','south-rev4-20261105');a.SetUserString('AIRole','sliding_door_leaf');a.SetUserString('AIFloor',f);a.SetUserString('BuildingZone','Dormitory');a.SetUserString('TargetSourceLayer','建-门');a.SetUserString('CADSource',door['source']);file.Objects.AddBrep(b,a);counts['sliding_door_leaf']=counts.get('sliding_door_leaf',0)+1
path=r+'verified-parts.3dm';assert not os.path.exists(path);assert file.Write(path,8)
json.dump(counts,open(r+'parts-counts.json','w'));result=counts
