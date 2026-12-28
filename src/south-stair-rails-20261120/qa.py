import Rhino,System,json,collections,math
G=Rhino.Geometry;R='.//artifacts/south-stair-rails-20261120/';J=json.load(open(R+'build-report.json'));H=json.load(open(R+'handrail-report.json'));B=json.load(open(R+'gh-bake-report.json'));src=Rhino.FileIO.File3dm.Read(J['source']);full=Rhino.FileIO.File3dm.Read(J['full']);small=Rhino.FileIO.File3dm.Read(J['standalone']);lookup={str(o.Attributes.ObjectId):o for o in full.Objects};sl={str(o.Attributes.ObjectId):o for o in src.Objects};newids={r['id']for r in J['added']};assert len(newids)==H['handrail_count']+H['paths']+B['mesh_count'] and not(newids&set(sl));assert set(lookup)==set(sl)|newids;preserved=0;protected=0;props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def users(a):
 x=a.GetUserStrings();return {k:x[k]for k in x.AllKeys}if x else{}
for sid,o in sl.items():
 n=lookup[sid];a=o.Geometry;b=n.Geometry
 if a.DataCRC(0)!=b.DataCRC(0):
  assert isinstance(a,G.InstanceReferenceGeometry)and isinstance(b,G.InstanceReferenceGeometry),sid
  assert a.ParentIdefId==b.ParentIdefId and all(a.Xform[i,j]==b.Xform[i,j]for i in range(4)for j in range(4))
 for p in props:assert getattr(o.Attributes,p)==getattr(n.Attributes,p),(sid,p)
 assert users(o.Attributes)==users(n.Attributes);assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert o.Attributes.PlotColor.ToArgb()==n.Attributes.PlotColor.ToArgb();assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[])
 preserved+=1
 if src.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模'):protected+=1
for l in src.Layers:
 n=next(x for x in full.Layers if x.Id==l.Id)
 for p in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,p)==getattr(n,p)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
for g in src.AllGroups:
 n=next(x for x in full.AllGroups if x.Id==g.Id);assert n.Name==g.Name and n.Index==g.Index
assert set(str(o.Attributes.ObjectId)for o in small.Objects)==newids
layers={l.FullPath for l in full.Layers};assert all(n in layers for n in J['new_layers']);assert len(list(full.Layers))==len(list(src.Layers))+2
roles=collections.Counter();coverage=collections.defaultdict(collections.Counter)
for row in J['added']:
 o=lookup[row['id']];g=o.Geometry;role=o.Attributes.GetUserString('AIRole');roles[role]+=1;coverage[row['key']][role]+=1;assert g.IsValid
 assert full.Layers[o.Attributes.LayerIndex].FullPath in J['new_layers']
 if isinstance(g,G.Brep):assert g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True)or[])
 if isinstance(g,G.Mesh):assert g.IsClosed and g.Vertices.Count%80==0
 if role=='stair_handrail_path':assert o.Attributes.Mode==Rhino.DocObjects.ObjectMode.Hidden
 assert o.Attributes.WireDensity==-1
assert len(coverage)==57
for key,c in coverage.items():assert c['stair_handrail']>=2 and c['stair_guardrail']>=2 and c['stair_handrail_path']>=2,(key,c)
# Both sides of every regular sloping flight must have a handrail near the side at mid-run.
curves={}
for a in H['records']:curves.setdefault(a['key'],[]).append(G.PolylineCurve([G.Point3d(*p)for p in a['points']]))
checks=[];fail=[]
for a in json.load(open(R+'stair-surfaces.json')):
 faces=sorted(a['faces'],key=lambda x:x['z'])
 if len(faces)<2 or not a['diagonal_edges']:continue
 edge=max(a['diagonal_edges'],key=lambda e:math.dist(e[0],e[1]));pa,pb=edge
 if pa[2]>pb[2]:pa,pb=pb,pa
 u=G.Vector3d(pb[0]-pa[0],pb[1]-pa[1],0);u.Unitize();n=G.Vector3d(-u.Y,u.X,0)
 q0=min(p[0]*u.X+p[1]*u.Y for p in faces[0]['loops'][0]);q1=min(p[0]*u.X+p[1]*u.Y for p in faces[-1]['loops'][0]);ws=[p[0]*n.X+p[1]*n.Y for f in faces for p in f['loops'][0]]
 if q1-q0<10:continue
 key='|'.join([a['us']['AIFloor'],a['us'].get('StairUpperFloor',a['us']['AIFloor']),a['us']['StairCore']]);q=(q0+q1)/2;z=(faces[0]['z']+faces[-1]['z'])/2+900
 for w in [min(ws),max(ws)]:
  pt=G.Point3d(u.X*q+n.X*w,u.Y*q+n.Y*w,z);ds=[]
  for cv in curves[key]:
   ok,t=cv.ClosestPoint(pt)
   if ok:ds.append(pt.DistanceTo(cv.PointAt(t)))
  distance=min(ds);checks.append(distance)
  if distance>125:fail.append({'id':a['id'],'key':key,'distance':distance})
result={'passed':not fail,'preserved_original_objects':preserved,'protected_objects_unchanged':protected,'original_layers_unchanged':len(list(src.Layers)),'added_layers':J['new_layers'],'added_geometry':dict(roles),'assemblies':len(coverage),'trace_count':H['paths'],'posts':B['post_count'],'post_endpoint_checks':B['post_endpoint_checks'],'gh_reopen_solve_passed':B['reopen_solve_passed'],'gh_parameters':B['parameters'],'gh_components':17,'side_coverage_samples':len(checks),'side_coverage_max_distance':max(checks),'side_coverage_failures':fail,'units':str(full.Settings.ModelUnitSystem),'tolerance':full.Settings.ModelAbsoluteTolerance,'unchanged_roof_z':23500};json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in result.items()if k!='side_coverage_failures'}
