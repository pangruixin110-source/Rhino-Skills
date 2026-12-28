import Rhino,System,json,os,math
from collections import Counter
G=Rhino.Geometry;R='.//artifacts/south-fourth-correction-20261117/';P=json.load(open(R+'final-plan.json'));T=.01
file=Rhino.FileIO.File3dm();file.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;file.Settings.ModelAbsoluteTolerance=T;l=Rhino.DocObjects.Layer();l.Name='verified-parts';file.Layers.Add(l);qa=[];counts=Counter();records=[]
def cv(ps,z):return G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps])
def ext(poly,z,h):
 fs=G.Brep.CreatePlanarBreps([cv(poly['outer'],z)]+[cv(q,z) for q in poly['holes']],T)
 if not fs:raise Exception('Cap failed')
 out=[]
 for face in fs:
  b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,h)),True)
  if not b or not b.IsValid or not b.IsSolid or len(b.DuplicateNakedEdgeCurves(True,True) or []):raise Exception('Invalid extrusion '+str(z)+' '+str(h))
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
  actual=abs(G.VolumeMassProperties.Compute(b).Volume);expected=G.AreaMassProperties.Compute(face).Area*abs(h)
  if abs(actual-expected)>max(1,expected*1e-6):raise Exception('Extrusion volume mismatch')
  out.append(b)
 return out

def add(b,f,z,role,source,meta=None):
 a=Rhino.DocObjects.ObjectAttributes();a.Name=role
 for k,v in dict(AIRun='south-fourth-correction-20261117',AIRole=role,AIFloor=f,BuildingZone=z['zone'],FloorBase=z['z'],FloorHeight=z['height'],TargetSourceLayer=source,SourceFloor=z['source_floor'],SourceCADMailUID=165,SourceCADSHA256='ef61ce331d9079423fc5e1314d1722cd832439348f488423da91c84cff065e3c',**(meta or {})).items():a.SetUserString(k,str(v))
 oid=file.Objects.AddBrep(b,a);counts[role]+=1;bb=b.GetBoundingBox(True);records.append({'id':str(oid),'floor':f,'zone':z['zone'],'role':role,'solid':b.IsSolid,'bbox':[[bb.Min.X,bb.Min.Y,bb.Min.Z],[bb.Max.X,bb.Max.Y,bb.Max.Z]]})
for f,fp in P.items():
 for zone in fp['zones']:
  z=zone['z'];h=zone['height']
  for ci,comp in enumerate(zone['walls']):
   stages=[]
   for lev in comp['levels']:
    for poly in lev['polygons']:
     stages+=ext(poly,z+lev['z0'],lev['z1']-lev['z0'])
   # Retain validated, non-overlapping vertical stages when union does not preserve volume.
   expected=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in stages);bodies=stages
   if len(stages)>1:
    union=G.Brep.CreateBooleanUnion(stages,T)
    if union and all(b.IsValid and b.IsSolid and not len(b.DuplicateNakedEdgeCurves(True,True) or []) for b in union):
     volume=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in union)
     if abs(volume-expected)<=max(1,expected*1e-6):bodies=list(union)
   for b in bodies:add(b,f,zone,'wall_solid','建-墙-砖',{'WallComponent':ci,'WallMethod':'union' if bodies is not stages else 'closed vertical stages'})
  for pi,poly in enumerate(zone['slabs']):
   for role,off,thick in [('slab_finish_200',0,200),('slab_structure_100',-200,100)]:
    for b in ext(poly,z+off,-thick):add(b,f,zone,role,'0-楼板线',{'ContourBasis':'UID165 source contour; curves sampled chord tolerance 0.1mm, 3F continuous union; higher floors may be split by building zone','SlabPolygon':pi})
  for ps in zone['doors']:
   start=[ps[0][0],ps[0][1],z];end=[ps[-1][0],ps[-1][1],z];b=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d(*start),G.Point3d(*end)),G.Vector3d(0,0,2200)).ToBrep();add(b,f,zone,'door_plane','建-门',{'BlockStart':json.dumps(start),'BlockEnd':json.dumps(end),'BlockHeight':2200})
  for d in zone['sliding']:
   for b in ext(d['leaf'],z,2200):add(b,f,zone,'sliding_door_leaf','建-门',{'CADSource':d['source'],'DoorGroup':d['group']})
  for poly in zone['windows']:
   ps=poly['outer'][:-1];es=[G.Line(G.Point3d(*ps[k],0),G.Point3d(*ps[(k+1)%len(ps)],0)) for k in range(len(ps))]
   # Exact rectangle axis, or principal longest side for a narrow rotated outline.
   if len(es)==4:
    k=min(range(4),key=lambda i:es[i].Length);a=es[k].PointAt(.5);b=es[(k+2)%4].PointAt(.5)
   else:
    u=max(es,key=lambda e:e.Length).Direction;u.Unitize();v=G.Vector3d(-u.Y,u.X,0);us=[q[0]*u.X+q[1]*u.Y for q in ps];vs=[q[0]*v.X+q[1]*v.Y for q in ps];mid=(min(vs)+max(vs))/2;a=G.Point3d(u.X*min(us)+v.X*mid,u.Y*min(us)+v.Y*mid,z+zone['window_sill']);b=G.Point3d(u.X*max(us)+v.X*mid,u.Y*max(us)+v.Y*mid,z+zone['window_sill'])
   a.Z=z+zone['window_sill'];b.Z=z+zone['window_sill'];wh=zone['window_height']
   if wh<=0:raise Exception('Non-positive window height')
   surf=G.Surface.CreateExtrusion(G.LineCurve(a,b),G.Vector3d(0,0,wh)).ToBrep();add(surf,f,zone,'window_plane','建-窗',{'BlockStart':json.dumps([a.X,a.Y,a.Z]),'BlockEnd':json.dumps([b.X,b.Y,b.Z]),'BlockHeight':wh})
  qa.append({'floor':f,'zone':zone['zone'],'z':z,'height':h,'slab_area_m2':zone['slab_area']/1e6})
path=R+'verified-update-parts.3dm';assert not os.path.exists(path);assert file.Write(path,8)
json.dump({'counts':dict(counts),'objects':len(records),'zones':qa,'records':records},open(R+'parts-report.json','w'),ensure_ascii=False,indent=2);result={'counts':dict(counts),'objects':len(records),'path':path}
