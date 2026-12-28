import Rhino,System,json,os,math
G=Rhino.Geometry;R='.//artifacts/south-height-20261119/';C=json.load(open(R+'height-plan.json'));P=json.load(open('.//artifacts/south-fourth-correction-20261117/final-plan.json'));old=C['old_z'];new=C['new_z'];H=C['heights'];f=Rhino.FileIO.File3dm.Read(C['source']);rows=[];wallremoved=[];wallnew=[];wallqa=[]
def ext(poly,z,h):
 loops=[G.PolylineCurve([G.Point3d(p[0],p[1],z)for p in ps])for ps in [poly['outer']]+poly.get('holes',[])]
 faces=G.Brep.CreatePlanarBreps(loops,.01);assert faces
 bs=[]
 for face in faces:
  b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,h)),True);assert b and b.IsValid and b.IsSolid
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
  bs.append(b)
 return bs

def zrel(v,hh):
 if v<=2200+.001:return v
 if v<2650-.001:return 2200+(v-2200)*(hh-950-2200)/450
 return v+(hh-3600)

def stair(g,z0,z1,ratio):
 # Keep 300mm stair-waist/landing depth while changing risers. Sloping lower edges identify bottom vertices.
 bb=g.GetBoundingBox(True)
 if abs(bb.Max.Z-bb.Min.Z-300)<.01:
  ng=g.DuplicateBrep();ng.Transform(G.Transform.Translation(0,0,z1+(bb.Max.Z-z0)*ratio-bb.Max.Z));return ng
 bottom=[]
 for e in g.Edges:
  a=e.PointAtStart;b=e.PointAtEnd
  if abs(a.Z-b.Z)>.01 and math.hypot(a.X-b.X,a.Y-b.Y)>5:bottom.extend([a,b])
 assert bottom,'No lower sloping edge found'
 def pt(p):
  low=any(p.DistanceTo(q)<.01 for q in bottom);z=z1+(p.Z-z0+(300 if low else 0))*ratio-(300 if low else 0);return G.Point3d(p.X,p.Y,z)
 parts=[]
 for face in g.Faces:
  loops=[]
  for loop in face.Loops:
   cv=loop.To3dCurve();segs=cv.DuplicateSegments()or[cv];assert all(s.IsLinear(.01)for s in segs)
   ps=[pt(s.PointAtStart)for s in segs];ps.append(ps[0]);loops.append(G.PolylineCurve(ps))
  faces=G.Brep.CreatePlanarBreps(loops,.01);assert faces and len(faces)==1;parts.extend(faces)
 j=G.Brep.JoinBreps(parts,.01);assert j and len(j)==1;ng=j[0];ng.MergeCoplanarFaces(.01)
 if ng.SolidOrientation==G.BrepSolidOrientation.Inward:ng.Flip()
 assert ng.IsValid and ng.IsSolid;return ng

src=Rhino.FileIO.File3dm.Read(C['source']);objects=list(src.Objects)
# Rebuild only affected wall components from the same validated CAD sections; retain door head and window sill.
for fl in ['3F','4F','5F','6F']:
 osrc=[o for o in objects if o.Attributes.GetUserString('AIRole')=='wall_solid'and o.Attributes.GetUserString('AIFloor')==fl]
 assert osrc
 for zone in P[fl]['zones']:
  for ci,comp in enumerate(zone['walls']):
   matches=[o for o in osrc if o.Attributes.GetUserString('BuildingZone')==zone['zone']and o.Attributes.GetUserString('WallComponent')==str(ci)];assert matches,(fl,zone['zone'],ci)
   template=matches[0].Attributes.Duplicate();stages=[]
   for lev in comp['levels']:
    z0=zrel(lev['z0'],H[fl]);z1=zrel(lev['z1'],H[fl])
    for poly in lev['polygons']:stages.extend(ext(poly,new[fl]+z0,z1-z0))
   expected=sum(abs(G.VolumeMassProperties.Compute(b).Volume)for b in stages);bodies=stages
   if len(stages)>1:
    u=G.Brep.CreateBooleanUnion(stages,.01)
    if u and all(b.IsValid and b.IsSolid for b in u)and abs(sum(abs(G.VolumeMassProperties.Compute(b).Volume)for b in u)-expected)<max(100,expected*1e-6):bodies=list(u)
   for b in bodies:
    a=template.Duplicate();a.ObjectId=System.Guid.NewGuid();a.SetUserString('FloorBase',str(new[fl]));a.SetUserString('FloorHeight',str(H[fl]));a.SetUserString('HeightRevision','20261119-user23500');a.SetUserString('PreviousWallIds',';'.join(str(o.Attributes.ObjectId)for o in matches));f.Objects.Add(b,a);wallnew.append(str(a.ObjectId))
   wallqa.append({'floor':fl,'zone':zone['zone'],'component':ci,'expected_volume':expected,'new_ids':wallnew[-len(bodies):]})
 for o in osrc:assert f.Objects.Delete(o.Attributes.ObjectId);wallremoved.append(str(o.Attributes.ObjectId))

for o in objects:
 a=o.Attributes.Duplicate();sid=str(a.ObjectId);layer=f.Layers[a.LayerIndex].FullPath;fl=a.GetUserString('AIFloor');role=a.GetUserString('AIRole')
 if not layer.startswith('AI建模::')or fl not in old or sid in wallremoved:continue
 g=o.Geometry;bb=g.GetBoundingBox(True);xf=G.Transform.Identity;ng=None;reason=None
 dz=new[fl]-old[fl];dh=H.get(fl,3600)-3600
 if role=='column_solid'and fl in H:
  height=bb.Max.Z-bb.Min.Z
  if abs(bb.Min.Z-new[fl])>.01 or abs(height-H[fl])>.01:
   xf.M22=H[fl]/height;xf.M23=new[fl]-xf.M22*bb.Min.Z;reason='column_floor_and_height'
 elif role=='railing_plane'and fl in H:
  if abs(bb.Min.Z-new[fl])>.01:xf=G.Transform.Translation(0,0,new[fl]-bb.Min.Z);reason='railing_floor_align_keep1200'
 elif role=='window_plane'and fl in ['3F','4F','5F','6F']:
  sill=bb.Min.Z-old[fl];height=bb.Max.Z-bb.Min.Z;xf.M22=(height+dh)/height;xf.M23=new[fl]+sill-xf.M22*bb.Min.Z;reason='window_keep_sill_adjust_head'
 elif role=='stair_solid':
  hi=a.GetUserString('StairUpperFloor');local=a.GetUserString('LocalStair')=='True' or not hi or hi==fl
  if local:
   if dz:xf=G.Transform.Translation(0,0,dz);reason='local_stair_translate_keep150'
  elif hi in old:
   ratio=(new[hi]-new[fl])/(old[hi]-old[fl])
   if abs(ratio-1)>1e-10:ng=stair(g,old[fl],new[fl],ratio);reason='cross_stair_new_riser_keep300waist';a.SetUserString('StairRiser',str(float(a.GetUserString('StairRiser'))*ratio))
   elif dz:xf=G.Transform.Translation(0,0,dz);reason='cross_stair_translate'
 elif dz and role in ['door_plane','sliding_door_leaf','slab_finish_200','slab_structure_100','site_infill','running_track_finish','sports_field_finish','sports_lane_paint']:
  xf=G.Transform.Translation(0,0,dz);reason='floor_translate_keep_dimensions'
 if not reason:continue
 if ng is None:ng=g.Duplicate();assert ng.Transform(xf)
 assert ng.IsValid,(sid,role)
 if isinstance(ng,G.Brep)and isinstance(g,G.Brep)and g.IsSolid:assert ng.IsSolid and not len(ng.DuplicateNakedEdgeCurves(True,True)or[])
 a.SetUserString('FloorBase',str(new[fl]));a.SetUserString('FloorHeight',str(H.get(fl,0)));a.SetUserString('HeightRevision','20261119-user23500')
 if role=='window_plane':a.SetUserString('Height',str(bb.Max.Z-bb.Min.Z+dh));a.SetUserString('BlockHeight',str(bb.Max.Z-bb.Min.Z+dh))
 for key in ['BlockStart','BlockEnd']:
  v=a.GetUserString(key)
  if v:
   try:q=json.loads(v);q[2]+=dz;a.SetUserString(key,json.dumps(q))
   except:pass
 assert f.Objects.Delete(a.ObjectId);f.Objects.Add(ng,a);nb=ng.GetBoundingBox(True);rows.append({'id':sid,'role':role,'floor':fl,'reason':reason,'old_z':[bb.Min.Z,bb.Max.Z],'new_z':[nb.Min.Z,nb.Max.Z]})
 json.dump({'processed_changes':len(rows),'current':fl+' '+role},open(R+'build-progress.json','w'))
out=R+'20261119-地上层高23500及楼梯修正-第1次修改.3dm';assert not os.path.exists(out);assert f.Write(out,8)
j={'path':out,'source':C['source'],'source_sha256':C['source_sha256'],'changes':rows,'wall_removed':wallremoved,'wall_new':wallnew,'wall_components':wallqa,'old_z':old,'new_z':new,'heights':H,'protected':'本人建模 untouched'};json.dump(j,open(R+'build-report.json','w'),ensure_ascii=False,indent=2);print(json.dumps({'path':out,'changes':len(rows),'old_wall_objects':len(wallremoved),'new_wall_objects':len(wallnew)},ensure_ascii=False))
