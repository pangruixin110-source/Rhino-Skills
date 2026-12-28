import Rhino,json,collections,math
G=Rhino.Geometry;R='.//artifacts/south-height-20261119/';J=json.load(open(R+'build-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);s=Rhino.FileIO.File3dm.Read(J['source']);lk={str(o.Attributes.ObjectId):o for o in f.Objects};sl={str(o.Attributes.ObjectId):o for o in s.Objects};changed={r['id']for r in J['changes']}|set(J['wall_removed']);pres=0;prot=0;props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def us(a):
 x=a.GetUserStrings();return {k:x[k]for k in x.AllKeys}if x else{}
for sid,o in sl.items():
 if sid in changed:continue
 n=lk[sid];a=o.Geometry;b=n.Geometry
 if a.DataCRC(0)!=b.DataCRC(0):
  assert isinstance(a,G.InstanceReferenceGeometry)and isinstance(b,G.InstanceReferenceGeometry),sid
  assert a.ParentIdefId==b.ParentIdefId and all(a.Xform[i,j]==b.Xform[i,j]for i in range(4)for j in range(4))
 for p in props:assert getattr(o.Attributes,p)==getattr(n.Attributes,p),(sid,p)
 assert us(o.Attributes)==us(n.Attributes) and o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb()
 pres+=1
 if s.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模'):prot+=1
assert prot==274
for l in s.Layers:
 n=next(x for x in f.Layers if x.Id==l.Id)
 for p in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,p)==getattr(n,p)
 assert l.Color.ToArgb()==n.Color.ToArgb()
for row in J['wall_components']:
 vv=0
 for sid in row['new_ids']:
  g=lk[sid].Geometry;assert g.IsValid and g.IsSolid;assert not len(g.DuplicateNakedEdgeCurves(True,True)or[]);vv+=abs(G.VolumeMassProperties.Compute(g).Volume)
 assert abs(vv-row['expected_volume'])<max(100,vv*1e-6)
checks=collections.Counter();stairs={};slabz={}
for o in f.Objects:
 a=o.Attributes;fl=a.GetUserString('AIFloor');role=a.GetUserString('AIRole');g=o.Geometry
 if not f.Layers[a.LayerIndex].FullPath.startswith('AI建模::')or fl not in J['new_z']:continue
 bb=g.GetBoundingBox(True);z=J['new_z'][fl];hh=J['heights'].get(fl)
 if role=='wall_solid'and fl in ['3F','4F','5F','6F']:assert g.IsSolid and g.IsValid and bb.Min.Z>=z-.01 and bb.Max.Z<=z+hh-300+.01;checks['wall']+=1
 if role=='column_solid'and hh:
  assert abs(bb.Min.Z-z)<.01 and abs(bb.Max.Z-z-hh)<.01,(str(a.ObjectId),fl,bb.Min.Z,bb.Max.Z);checks['column']+=1
 if role=='railing_plane'and hh:assert abs(bb.Min.Z-z)<.01 and abs(bb.Max.Z-bb.Min.Z-1200)<.01;checks['railing']+=1
 if role in ['door_plane','sliding_door_leaf']and hh:assert abs(bb.Min.Z-z)<.01 and abs(bb.Max.Z-z-2200)<.01;checks['door']+=1
 if role=='window_plane'and fl in ['3F','4F','5F','6F']:
  sill=0 if fl=='3F'and a.GetUserString('BuildingZone')=='Dormitory'else 900
  assert abs(bb.Min.Z-z-sill)<.01 and abs(bb.Max.Z-z-hh+950)<.01,(fl,a.GetUserString('BuildingZone'),bb.Min.Z,bb.Max.Z);checks['window']+=1
 if role in ['slab_finish_200','slab_structure_100']:
  assert abs(bb.Max.Z-bb.Min.Z-(200 if role=='slab_finish_200'else 100))<.01
  if not a.GetUserString('LocalDrop'):
   off=0 if role=='slab_finish_200'else -200;assert abs(bb.Max.Z-z-off)<.01,(fl,bb.Max.Z,z,role)
  slabz.setdefault(fl,set()).add(round(bb.Max.Z+(200 if role=='slab_structure_100'else 0),3));checks['slab']+=1
 if role=='stair_solid':
  assert g.IsValid and g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True)or[])
  hi=a.GetUserString('StairUpperFloor');key=(fl,hi,a.GetUserString('StairCore'));stairs.setdefault(key,[]).append(o)
for (fl,hi,key),obs in stairs.items():
 if hi not in J['new_z']or hi==fl or obs[0].Attributes.GetUserString('LocalStair')=='True':continue
 assert abs(max(o.Geometry.GetBoundingBox(True).Max.Z for o in obs)-J['new_z'][hi])<.01,(fl,hi,key)
for row in J['changes']:
 if row['role']in ['slab_finish_200','slab_structure_100']:
  a=sl[row['id']].Geometry;b=lk[row['id']].Geometry;assert abs(abs(G.VolumeMassProperties.Compute(a).Volume)-abs(G.VolumeMassProperties.Compute(b).Volume))<max(100,abs(G.VolumeMassProperties.Compute(a).Volume)*1e-7)
# Recheck CAD-derived wall material and door/window opening probes at remapped Z.
wallsets={}
for o in f.Objects:
 if o.Attributes.GetUserString('AIRole')=='wall_solid':wallsets.setdefault((o.Attributes.GetUserString('AIFloor'),o.Attributes.GetUserString('BuildingZone')),[]).append(o.Geometry)
probes=0
for sample in json.load(open('.//artifacts/south-fourth-correction-20261117/qa-samples.json')):
 fl=sample['floor']
 if fl not in ['3F','4F','5F','6F']or sample['kind']=='slab_hole':continue
 p=sample['point'];rel=p[2]-J['old_z'][fl];hh=J['heights'][fl]
 if rel>2200:
  rel=2200+(rel-2200)*(hh-3150)/450 if rel<2650 else rel+(hh-3600)
 point=G.Point3d(p[0],p[1],J['new_z'][fl]+rel);inside=any(g.IsPointInside(point,.01,True)for g in wallsets[(fl,sample['zone'])]);assert inside==sample['inside'],(fl,sample['zone'],sample['kind'],p);probes+=1
result={'passed':True,'unchanged_objects':pres,'protected_objects_unchanged':prot,'unchanged_layers':len(list(s.Layers)),'changed_existing':len(J['changes']),'walls_replaced':len(J['wall_removed']),'new_walls':len(J['wall_new']),'checks':dict(checks),'wall_opening_material_probes':probes,'cross_stair_assemblies_checked':sum(1 for lo,hi,k in stairs if hi in J['new_z']and lo!=hi),'roof_z':J['new_z']['RF'],'slab_z':{k:sorted(v)for k,v in slabz.items()},'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance};json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2);print(json.dumps(result,ensure_ascii=False))
