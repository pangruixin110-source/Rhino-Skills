import Rhino,json,math,System
G=Rhino.Geometry;R='.//artifacts/south-stairs-all-20261118/';O='.//artifacts/south-stairs-20261118/';J=json.load(open(R+'build-report.json'));P=json.load(open(R+'all-plan-final.json'));old=json.load(open(O+'5f-build-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);orig=Rhino.FileIO.File3dm.Read(O+'邮件原件-只读备份.3dm');src=Rhino.FileIO.File3dm.Read(J['source']);lookup={str(o.Attributes.ObjectId):o for o in f.Objects};slabskip={x['original_id']for x in J['slab_changes']}|{x['id']for x in old['slab_changes']};preserved=0;protected=0;block_cache_checked=0
props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def users(a):
 v=a.GetUserStrings();return {k:v[k]for k in v.AllKeys}if v else {}
for o in orig.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in slabskip:continue
 n=lookup[sid];ga=o.Geometry;gb=n.Geometry
 if ga.DataCRC(0)!=gb.DataCRC(0):
  assert isinstance(ga,G.InstanceReferenceGeometry)and isinstance(gb,G.InstanceReferenceGeometry),sid
  assert ga.ParentIdefId==gb.ParentIdefId and all(ga.Xform[i,j]==gb.Xform[i,j]for i in range(4)for j in range(4)),sid;block_cache_checked+=1
 for p in props:assert getattr(o.Attributes,p)==getattr(n.Attributes,p),(sid,p)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb() and o.Attributes.PlotColor.ToArgb()==n.Attributes.PlotColor.ToArgb() and users(o.Attributes)==users(n.Attributes)
 preserved+=1
 if orig.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模'):protected+=1
for l in orig.Layers:
 n=next(x for x in f.Layers if x.Id==l.Id)
 for p in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,p)==getattr(n,p),(l.Name,p)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
newids=J['new_stair_ids']+J['retained_5f_stairs'];assert len(newids)==len(set(newids));valid=0
for sid in newids:
 g=lookup[sid].Geometry;assert g.IsValid and g.IsSolid;assert not len(g.DuplicateNakedEdgeCurves(True,True)or[]);assert abs(G.VolumeMassProperties.Compute(g).Volume)>1;valid+=1
for a in J['assemblies']:
 bb=G.BoundingBox.Empty
 for sid in a['ids']:bb.Union(lookup[sid].Geometry.GetBoundingBox(True))
 assert abs(bb.Max.Z-a['z']-a['height'])<.01,(a['key'],bb.Max.Z,a['z']+a['height']);assert abs(a['riser']*a['N']-a['height'])<.001
 if a['local']:assert a['riser']==150
# Retained/refined 5F assemblies keep their original storey elevations and riser totals.
for a in old['assemblies']:
 z=json.load(open(O+'5f-native-plan.json'))['floor_z'][a['lo']];bb=G.BoundingBox.Empty
 for sid in a['ids']:bb.Union(lookup[sid].Geometry.GetBoundingBox(True))
 assert abs(bb.Max.Z-z-3600)<.01 and abs(a['risers']*a['riser']-3600)<.001
# Native volume balance: floor lowering preserves mass, openings remove exactly their recorded native volumes.
srclook={str(o.Attributes.ObjectId):o for o in src.Objects};volume_checks=0
for row in J['slab_changes']:
 sid=row['original_id'];before=abs(G.VolumeMassProperties.Compute(srclook[sid].Geometry).Volume);after=0
 for rid in row['remaining_ids']:after+=abs(G.VolumeMassProperties.Compute(lookup[rid].Geometry).Volume)
 lower=[o for o in f.Objects if o.Attributes.GetUserString('OriginalSlabId')==sid and o.Attributes.GetUserString('AIRun')=='south-stairs-all-20261118']
 for o in lower:
  g=o.Geometry;assert g.IsValid and g.IsSolid;after+=abs(G.VolumeMassProperties.Compute(g).Volume);delta=float(o.Attributes.GetUserString('LocalDrop'));b0=srclook[sid].Geometry.GetBoundingBox(True);b1=g.GetBoundingBox(True);assert abs((b0.Max.Z-b1.Max.Z)-delta)<.01
 expected=sum(x['removed_volume']for x in row['operations']if x['type']=='opening');assert abs(before-after-expected)<max(100,expected*.00001),(sid,before-after,expected);volume_checks+=1
# Probe floor opening interiors using actual original slab occupancy, and probe each closed lowered room at old/new Z.
slabs={fl:[o.Geometry for o in f.Objects if o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']]for fl in P['floor_z']};oldslabs={fl:[o.Geometry for o in src.Objects if o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']]for fl in P['floor_z']};samples=0;drop_samples=0
for a in P['assemblies']:
 if a['local']:continue
 fl=a['hi'];ps=a['hole']['outer'];xs=[p[0]for p in ps];ys=[p[1]for p in ps];x0,x1=min(xs),max(xs);y0,y1=min(ys),max(ys);curve=G.PolylineCurve([G.Point3d(p[0],p[1],0)for p in ps])
 for i in range(1,5):
  for j in range(1,5):
   x=x0+(x1-x0)*i/5;y=y0+(y1-y0)*j/5
   if curve.Contains(G.Point3d(x,y,0),G.Plane.WorldXY,.01)!=G.PointContainment.Inside:continue
   for dz in [-100,-250]:
    p=G.Point3d(x,y,P['floor_z'][fl]+dz)
    if any(g.IsPointInside(p,.01,True)for g in oldslabs[fl]):assert not any(g.IsPointInside(p,.01,True)for g in slabs[fl]),(a['key'],p);samples+=1
for d in P['drops']:
 fl=d['floor'];ps=d['polygon']['outer'];xs=[p[0]for p in ps];ys=[p[1]for p in ps];curve=G.PolylineCurve([G.Point3d(p[0],p[1],0)for p in ps]);count=0
 for i in range(1,9):
  for j in range(1,9):
   x=min(xs)+(max(xs)-min(xs))*i/9;y=min(ys)+(max(ys)-min(ys))*j/9
   if curve.Contains(G.Point3d(x,y,0),G.Plane.WorldXY,.01)!=G.PointContainment.Inside:continue
   p=G.Point3d(x,y,P['floor_z'][fl]-100)
   if not any(g.IsPointInside(p,.01,True)for g in oldslabs[fl]):continue
   assert not any(g.IsPointInside(p,.01,True)for g in slabs[fl]),('Room old level still filled',d['keys'],p)
   p.Z-=d['height'];assert any(g.IsPointInside(p,.01,True)for g in slabs[fl]),('Room lower level missing',d['keys'],p);count+=1;drop_samples+=1
 assert count>0,d['keys']
# Explicit user exception: there is no additional 3F lowering operation.
assert all(d['floor']!='3F'for d in P['drops'])
result={'passed':True,'unchanged_original_geometry_and_attributes':preserved,'protected_objects_unchanged':protected,'original_layers_unchanged':len(list(orig.Layers)),'instance_bbox_cache_semantically_checked':block_cache_checked,'valid_closed_stair_solids':valid,'stair_assemblies':len(J['assemblies'])+len(old['assemblies']),'new_assemblies':len(J['assemblies']),'modified_original_floor_objects':len(slabskip),'closed_lowered_spaces':len(P['drops']),'lowered_native_parts':len(J['lowered_slab_ids']),'floor_mass_balance_checks':volume_checks,'opening_probe_count':samples,'lowered_room_probe_count':drop_samples,'3F_exception_respected':True,'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance};json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2)
