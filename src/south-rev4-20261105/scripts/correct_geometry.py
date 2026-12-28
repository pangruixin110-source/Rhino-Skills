import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';p=json.load(open(r+'update-plan.json'))['floors'];fix=json.load(open(r+'correction-plan.json'));m=json.load(open(r+'merge-report.json'));added=[];removed=[]
def ext(poly,z,h):
 cv=lambda ps:G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps]);fs=G.Brep.CreatePlanarBreps([cv(poly['outer'])]+[cv(q) for q in poly['holes']],.01);out=[]
 for face in fs or []:
  b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,h)),True)
  if not b.IsValid or not b.IsSolid:raise Exception('invalid correction')
  out.append(b)
 return out
def add(b,a):
 a=a.Duplicate();a.ObjectId=System.Guid.Empty;oid=doc.Objects.AddBrep(b,a);assert oid!=System.Guid.Empty;added.append(str(oid))
for f,rows in fix['lintels'].items():
 walls=[o for o in doc.Objects if o.Attributes.GetUserString('AIRole')=='wall_solid' and o.Attributes.GetUserString('AIFloor')==f and o.Attributes.GetUserString('BuildingZone')=='Dormitory'];beams=[b for row in rows for b in ext(row['poly'],p[f]['z']+2200,1100)];allgeo=[o.Geometry.DuplicateBrep() for o in walls]+beams
 bs=G.Brep.CreateBooleanUnion(allgeo,.01)
 if not bs or any(not b.IsValid or not b.IsSolid for b in bs):raise Exception('Lintel merge failed '+f)
 for b in bs:add(b,walls[0].Attributes)
 for o in walls:
  removed.append(str(o.Id));doc.Objects.Show(o.Id,True);assert doc.Objects.Delete(o.Id,True)
# rebuild only 3F teaching plates that failed area/volume audit
for role,z,h in [('slab_finish_200',8600,-200),('slab_structure_100',8400,-100)]:
 old=[o for o in doc.Objects if o.Attributes.GetUserString('AIFloor')=='3F' and o.Attributes.GetUserString('AIRole')==role and o.Attributes.GetUserString('BuildingZone')=='Teaching'];assert len(old)==1
 stages=[b for poly in fix['slab3F'] for b in ext(poly,z,h)];joined=G.Brep.CreateBooleanUnion(stages,.01)
 bs=list(joined) if joined and all(b.IsValid and b.IsSolid for b in joined) else stages
 actual=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in bs);orig=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in stages)
 if abs(actual-orig)>max(1,orig*1e-6):raise Exception('Plate merge volume changed')
 for b in bs:add(b,old[0].Attributes)
 for o in old:removed.append(str(o.Id));doc.Objects.Show(o.Id,True);assert doc.Objects.Delete(o.Id,True)
m['created_ids']=[x for x in m['created_ids'] if x not in removed]+added;m['correction_removed_ids']=removed;m['correction_added_ids']=added;json.dump(m,open(r+'merge-report.json','w'));result={'added':len(added),'replaced':len(removed)}
