import Rhino,json,collections
G=Rhino.Geometry;r='.//artifacts/south-fourth-correction-20261117/';f=Rhino.FileIO.File3dm.Read(r+'verified-update-parts.3dm');plan=json.load(open(r+'final-plan.json'));rows=list(f.Objects);groups=collections.defaultdict(list);bad=[];solids=0;vols=collections.defaultdict(float)
for o in rows:
 a=o.Attributes;g=o.Geometry;role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor');zone=a.GetUserString('BuildingZone');zz=next(z for z in plan[fl]['zones'] if z['zone']==zone);b=g.GetBoundingBox(True)
 if not g.IsValid:bad.append(('invalid',str(o.Id)))
 if role in ['wall_solid','slab_finish_200','slab_structure_100','sliding_door_leaf']:
  solids+=1
  if not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or []):bad.append(('open',str(o.Id)))
  if role.startswith('slab_'):vols[(fl,zone,role)]+=abs(G.VolumeMassProperties.Compute(g).Volume)
 if role in ['door_plane','sliding_door_leaf']:
  if abs(b.Min.Z-zz['z'])>.01 or abs(b.Max.Z-zz['z']-2200)>.01:bad.append(('door_height',str(o.Id)))
 if role=='window_plane':
  if abs(b.Min.Z-zz['z']-zz['window_sill'])>.01 or abs(b.Max.Z-(zz['z']+zz['height']-950))>.01:bad.append(('window_height',str(o.Id)))
 groups[(fl,zone,role)].append(g)
volume_errors=[]
for fl,fp in plan.items():
 for z in fp['zones']:
  for role,t in [('slab_finish_200',200),('slab_structure_100',100)]:
   expected=z['slab_area']*t;actual=vols[(fl,z['zone'],role)]
   if abs(expected-actual)>max(10,expected*1e-6):volume_errors.append({'floor':fl,'zone':z['zone'],'role':role,'expected':expected,'actual':actual})
failed=[];counts=collections.Counter();samples=json.load(open(r+'qa-samples.json'))
for s in samples:
 role='slab_finish_200' if s['kind']=='slab_hole' else 'wall_solid';pt=G.Point3d(*s['point']);inside=any(g.IsPointInside(pt,.01,True) for g in groups[(s['floor'],s['zone'],role)]);counts[s['kind']]+=1
 if inside!=s['inside']:failed.append(dict(s,actual_inside=inside))
assert sum(o.Attributes.GetUserString('AIFloor')=='3F' and o.Attributes.GetUserString('AIRole')=='slab_finish_200' for o in rows)==1
report={'third_floor_slab_continuous':True,'objects':len(rows),'valid_closed_solids':solids,'invalid_or_dimension':bad,'slab_volume_errors':volume_errors,'sample_counts':dict(counts),'failed_samples':failed};json.dump(report,open(r+'parts-qa.json','w'),ensure_ascii=False,indent=2);result={**report,'failed_samples':failed[:10]}
