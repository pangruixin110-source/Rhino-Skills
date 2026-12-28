import Rhino,System,json,collections,random,math
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';J=json.load(open(R+'build-report.json'));P=json.load(open(R+'wall-plan.json'));Q=json.load(open(R+'parts-report.json'));F=json.load(open(R+'floor-report.json'));B=json.load(open(R+'gh-bake-report.json'));src=Rhino.FileIO.File3dm.Read(J['source']);f=Rhino.FileIO.File3dm.Read(J['full']);old={str(o.Attributes.ObjectId):o for o in src.Objects};lu={str(o.Attributes.ObjectId):o for o in f.Objects};removed={r['id']for r in J['removed']}|{r['old_id']for r in J['floor_changes']};moved={r['id']:r for r in J['moved']};added={r['id']for r in J['added']};assert set(lu)==(set(old)-removed)|added;props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity'];pres=0;prot=0;outside_stairs=0
for sid,o in old.items():
 if sid in removed:continue
 n=lu[sid];a=o.Geometry.Duplicate()
 if sid in moved:a.Transform(G.Transform.Translation(0,0,moved[sid]['dz']))
 if a.DataCRC(0)!=n.Geometry.DataCRC(0):assert isinstance(a,G.InstanceReferenceGeometry)and isinstance(n.Geometry,G.InstanceReferenceGeometry)and a.ParentIdefId==n.Geometry.ParentIdefId and all(a.Xform[i,k]==n.Geometry.Xform[i,k]for i in range(4)for k in range(4)),sid
 if sid in moved:continue
 for k in props:assert getattr(o.Attributes,k)==getattr(n.Attributes,k),(sid,k)
 us=o.Attributes.GetUserStrings();ns=n.Attributes.GetUserStrings();assert {k:us[k]for k in us.AllKeys}=={k:ns[k]for k in ns.AllKeys};assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);pres+=1;prot+=src.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模');outside_stairs+=o.Attributes.GetUserString('AIRole')=='stair_solid'
assert len(list(src.Layers))==len(list(f.Layers))
for l in src.Layers:
 n=next(l2 for l2 in f.Layers if l2.Id==l.Id)
 for p in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,p)==getattr(n,p)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
for r in J['added']:
 b=lu[r['id']].Geometry;assert b.IsValid,r['id']
 if isinstance(b,G.Brep):assert b.IsSolid and not len(b.DuplicateNakedEdgeCurves(True,True)or[])
 if isinstance(b,G.Mesh):assert b.IsClosed
# Exact comparison of wall volume to staged 2D CAD area-height sum.
for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:
 walls=[o.Geometry for o in f.Objects if o.Attributes.GetUserString('AIRun')=='south-dorm-20261123'and o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')=='wall_solid'];assert len(walls)==1
 v=sum(abs(G.VolumeMassProperties.Compute(b).Volume)for b in walls);assert abs(v-P['expected_wall_volume'])<max(10,v*1e-6),(fl,v,P['expected_wall_volume']);bb=walls[0].GetBoundingBox(True);assert abs(bb.Min.Z-z)<.01 and abs(bb.Max.Z-z-3300)<.01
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
# Source teaching portions of split slab bodies remain at identical world geometry.
cutters=Rhino.FileIO.File3dm.Read(R+'宿舍分区及洞口切体-最终.3dm');zone=list(cutters.Objects)[0].Geometry;outsidechecks=0
for ch in F['changes']:
 original=old[ch['old_id']].Geometry;rest=[lu[s].Geometry for s in ch['kept_teaching_ids']];expected=ch['old_volume']-ch['removed_dorm_volume']-ch.get('discarded_dorm_micro_sliver_volume',0);actual=sum(abs(G.VolumeMassProperties.Compute(b).Volume)for b in rest);assert abs(expected-actual)<max(100,abs(expected)*1e-6)
 bb=original.GetBoundingBox(True)
 for _ in range(160):
  x=rng.uniform(bb.Min.X,bb.Max.X);y=rng.uniform(bb.Min.Y,bb.Max.Y);z=(bb.Min.Z+bb.Max.Z)/2;p=G.Point3d(x,y,z)
  if zone.IsPointInside(p,.01,False):continue
  assert original.IsPointInside(p,.01,False)==any(b.IsPointInside(p,.01,False)for b in rest),ch;outsidechecks+=1
for row in F['new']:
 b=lu[row['id']].Geometry;bb=b.GetBoundingBox(True);assert abs(bb.Min.Z-row['z'][0])<.01 and abs(bb.Max.Z-row['z'][1])<.01
for asb in Q['stairs']:
 parts=[lu[i].Geometry for i in asb['ids']];assert abs(min(b.GetBoundingBox(True).Min.Z for b in parts)-(asb['base_z']-300))<.01;assert abs(max(b.GetBoundingBox(True).Max.Z for b in parts)-asb['top_z'])<.01
 for b in parts:assert all(ff.IsPlanar(.01)for ff in b.Faces)
# Original 3F continuous floor objects remain unchanged; source teaching roof still23500.
slab3=[o for o in src.Objects if o.Attributes.GetUserString('AIFloor')=='3F'and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']]
assert all(str(o.Attributes.ObjectId)in lu and o.Geometry.DataCRC(0)==lu[str(o.Attributes.ObjectId)].Geometry.DataCRC(0)for o in slab3)
result={'passed':not fail,'unchanged_original_objects':pres,'protected_objects_unchanged':prot,'untouched_stair_solids':outside_stairs,'original_layers_unchanged':len(list(src.Layers)),'repositioned_balcony_rails':len(moved),'new_wall_solids':4,'standard_door_groups':len(P['doors']),'door_types':dict(collections.Counter(d['type']for d in P['doors'])),'stair_windows_per_level':len(P['windows']),'door_window_checks':openchecks,'wall_room_checks':materialchecks,'teaching_slab_outside_checks':outsidechecks,'new_stair_assemblies':len(Q['stairs']),'new_stair_solids':sum(len(s['ids'])for s in Q['stairs']),'new_rail_posts':B['post_count'],'gh_reopen_verified':B['reopen_solve_passed'],'dorm_floor_z':J['dorm_floor_z'],'3F_slab_unchanged':True,'failures':fail};json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in result.items()if k!='failures'}
