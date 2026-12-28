import Rhino,System,json,collections,random,math
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/';J=json.load(open(R+'build-report.json'));src=Rhino.FileIO.File3dm.Read(J['source']);f=Rhino.FileIO.File3dm.Read(J['path']);lu={str(o.Attributes.ObjectId):o for o in f.Objects};oldlu={str(o.Attributes.ObjectId):o for o in src.Objects};removed=set(J['removed']);added={r['id']for r in J['added']};assert set(lu)==(set(oldlu)-removed)|added;props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity'];pres=0;prot=0;rails=0;stairs=0;drops=0
for sid,o in oldlu.items():
 if sid in removed:
  assert o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']and not o.Attributes.GetUserString('LocalDrop');continue
 n=lu[sid];a=o.Geometry;b=n.Geometry
 if a.DataCRC(0)!=b.DataCRC(0):assert isinstance(a,G.InstanceReferenceGeometry)and isinstance(b,G.InstanceReferenceGeometry)and a.ParentIdefId==b.ParentIdefId and all(a.Xform[i,j]==b.Xform[i,j]for i in range(4)for j in range(4)),sid
 for p in props:assert getattr(o.Attributes,p)==getattr(n.Attributes,p),(sid,p)
 ua=o.Attributes.GetUserStrings();ub=n.Attributes.GetUserStrings();assert {k:ua[k]for k in ua.AllKeys}=={k:ub[k]for k in ub.AllKeys};assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert o.Attributes.PlotColor.ToArgb()==n.Attributes.PlotColor.ToArgb();assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[])
 pres+=1;prot+=src.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模');role=o.Attributes.GetUserString('AIRole')or'';rails+=role.startswith('stair_handrail')or role=='stair_guardrail';stairs+=role=='stair_solid';drops+=bool(o.Attributes.GetUserString('LocalDrop'))
assert len(list(src.Layers))==len(list(f.Layers))
for l in src.Layers:
 n=next(x for x in f.Layers if x.Id==l.Id)
 for p in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,p)==getattr(n,p)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
for grp in src.AllGroups:
 ng=next(x for x in f.AllGroups if x.Id==grp.Id);assert ng.Index==grp.Index and ng.Name==grp.Name
for row in J['added']:
 b=lu[row['id']].Geometry;assert isinstance(b,G.Brep)and b.IsValid and b.IsSolid and not len(b.DuplicateNakedEdgeCurves(True,True)or[]);bb=b.GetBoundingBox(True);assert abs(bb.Min.Z-row['z'][0])<.01 and abs(bb.Max.Z-row['z'][1])<.01;vol=abs(G.VolumeMassProperties.Compute(b).Volume);assert abs(vol-row['volume'])<max(1,vol*1e-8)
# A continuous third-floor slab must have one connected face graph per material layer.
for role in ['slab_finish_200','slab_structure_100']:
 bs=[lu[r['id']].Geometry for r in J['added']if r['floor']=='3F'and r['role']==role];assert len(bs)==1
 b=bs[0];seen=set();pending=[0]
 while pending:
  i=pending.pop()
  if i in seen:continue
  seen.add(i);pending.extend(int(x)for x in b.Faces[i].AdjacentFaces()if int(x)not in seen)
 assert len(seen)==b.Faces.Count,('3F disconnected shell',len(seen),b.Faces.Count)
# Independent occupancy checks against exact CAD curves and actual void masks.
c=Rhino.FileIO.File3dm.Read(R+'boundary-curves.3dm');cc={str(o.Attributes.ObjectId):o.Geometry for o in c.Objects};m=Rhino.FileIO.File3dm.Read(R+'preserved-voids.3dm');plan=json.load(open(R+'frame-plan.json'));rng=random.Random(172);nchecks=0;holechecks=0;fail=[];expectedareas=[]
for fr in plan:
 fl=fr['floor'];curves=[]
 for sid in fr['curves']:
  if sid in J['roof_cad_wells_replaced_with_original']:continue
  cv=cc[sid].DuplicateCurve();cv.Transform(G.Transform.Translation(*fr['offset'],0))
  if not cv.IsClosed:
   ok,pl=cv.TryGetPolyline();assert ok;ps=list(pl);ps[-1]=ps[0];cv=G.PolylineCurve(ps)
  curves.append(cv)
 masks=[o.Geometry for o in m.Objects if o.Attributes.GetUserString('AIFloor')==fl];plates=[o.Geometry for o in f.Objects if o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')=='slab_finish_200'and not o.Attributes.GetUserString('LocalDrop')];assert plates;z=plates[0].GetBoundingBox(True).Center.Z;points=[G.Point3d(rng.uniform(16000,142000),rng.uniform(21000,108000),0)for _ in range(220)]
 for mask in masks:
  bb=mask.GetBoundingBox(True)
  for ix in range(1,6):
   for iy in range(1,6):
    q=G.Point3d(bb.Min.X+(bb.Max.X-bb.Min.X)*ix/6,bb.Min.Y+(bb.Max.Y-bb.Min.Y)*iy/6,0)
    if mask.IsPointInside(q,.01,True):points.append(q);holechecks+=1
 for cv in curves:
  for t in cv.DivideByCount(35,True)or[]:
   p=cv.PointAt(t);tan=cv.TangentAt(t);tan.Z=0
   if tan.IsTiny():continue
   tan.Unitize();normal=G.Vector3d(-tan.Y,tan.X,0)
   for sign in [-1,1]:points.append(p+normal*sign*3)
 for q in points:
  states=[cv.Contains(q,G.Plane.WorldXY,.01)for cv in curves]
  if any(v==G.PointContainment.Coincident for v in states):continue
  expected=sum(v==G.PointContainment.Inside for v in states)%2==1 and not any(b.IsPointInside(q,.01,False)for b in masks)
  actual=any(b.IsPointInside(G.Point3d(q.X,q.Y,z),.01,False)for b in plates);nchecks+=1
  if actual!=expected:fail.append({'floor':fl,'point':[q.X,q.Y],'expected':expected,'actual':actual})
 # Compare exact curve area minus original actual void intersections, with no silent loss of CAD regions.
 r=next(r for r in J['floors']if r['floor']==fl)
 assert r['raw_area_m2']>fr['area_m2']-.05,(fl,'CAD area missing')
 assert r['preserved_void_intersection_m2']<=sum(abs(G.VolumeMassProperties.Compute(b).Volume)/2000/1e6 for b in masks)+.01,(fl,'excess cut')
 actualarea=sum(abs(G.VolumeMassProperties.Compute(b).Volume)/200/1e6 for b in plates)
 assert abs(actualarea-r['final_area_m2'])<.0001,(fl,'saved area mismatch',actualarea,r['final_area_m2'])
 expectedareas.append({'floor':fl,'slab_area_m2':sum(abs(G.VolumeMassProperties.Compute(b).Volume)/200/1e6 for b in plates),'new_regions':r['final_regions'],'unchanged':r.get('unchanged',False)})
result={'passed':not fail,'preserved_objects':pres,'protected_objects':prot,'unchanged_stairs':stairs,'unchanged_rail_objects':rails,'unchanged_local_drop_parts':drops,'original_layers_unchanged':len(list(src.Layers)),'removed_slabs':len(removed),'new_slabs':len(added),'occupancy_checks':nchecks,'preserved_hole_samples':holechecks,'failures':fail,'floors':expectedareas,'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance};json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in result.items()if k!='failures'}
