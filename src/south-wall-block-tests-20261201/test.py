import Rhino,System,json,base64,hashlib,math,time
from pathlib import Path
from collections import defaultdict,Counter
G=Rhino.Geometry;W=Path('.//artifacts/south-wall-block-tests-20261201');A=json.loads((W.parent/'south-small-model-20261201/archive.json').read_text());source=A['path'];assert hashlib.sha256(Path(source).read_bytes()).hexdigest()==A['sha256'];F=Rhino.FileIO.File3dm.Read(source);op=Rhino.FileIO.SerializationOptions();op.WriteRenderMeshes=False;op.WriteAnalysisMeshes=False;tol=.001
def size(g):return len(base64.b64decode(json.loads(g.ToJSON(op))['data']))
def write(f,name):
 p=W/name;assert not p.exists();opt=Rhino.FileIO.File3dmWriteOptions();opt.Version=9;opt.SaveUserData=True
 for t in [Rhino.DocObjects.ObjectType.Brep,Rhino.DocObjects.ObjectType.Extrusion,Rhino.DocObjects.ObjectType.SubD]:opt.EnableRenderMeshes(t,False);opt.EnableAnalysisMeshes(t,False)
 assert f.Write(str(p),opt);return {'path':str(p),'bytes':p.stat().st_size}
def brep(g):return g.ToBrep()if isinstance(g,G.Extrusion)else g
def area(g):
 p=G.AreaMassProperties.Compute(g);return p.Area if p else float('nan')
def surface_checks(a,b):
 maxd=0;checks=0
 for left,right in [(a,b),(b,a)]:
  for f in left.Faces:
   du,dv=f.Domain(0),f.Domain(1)
   for u0,v0 in [(.25,.25),(.5,.5),(.75,.75)]:
    u,v=du.ParameterAt(u0),dv.ParameterAt(v0)
    if f.IsPointOnFace(u,v)==G.PointFaceRelation.Exterior:continue
    p=f.PointAt(u,v);d=p.DistanceTo(right.ClosestPoint(p));maxd=max(maxd,d);checks+=1
    if d>tol:return False,maxd,checks
  for vert in left.Vertices:
   d=vert.Location.DistanceTo(right.ClosestPoint(vert.Location));maxd=max(maxd,d);checks+=1
   if d>tol:return False,maxd,checks
 return True,maxd,checks
def invariants(a,b):
 if not b.IsValid or a.IsSolid!=b.IsSolid:return False
 ba,bb=a.GetBoundingBox(True),b.GetBoundingBox(True)
 if ba.Min.DistanceTo(bb.Min)>tol or ba.Max.DistanceTo(bb.Max)>tol:return False
 aa,ab=area(a),area(b)
 if not math.isfinite(aa)or not math.isfinite(ab)or abs(aa-ab)>max(.01,abs(aa)*1e-8):return False
 if a.IsSolid:
  va,vb=G.VolumeMassProperties.Compute(a).Volume,G.VolumeMassProperties.Compute(b).Volume
  if abs(va-vb)>max(.01,abs(va)*1e-8)or len(b.DuplicateNakedEdgeCurves(True,True)or[]):return False
 return True

# Test A: actual adjacent coplanar merge, trim-surface shrink, compact; keep only smaller valid results.
S=Rhino.FileIO.File3dm.Read(source);wall_results=[];replaced=[]
for i,o in enumerate(F.Objects):
 l=F.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath
 if l not in ['AI建模::建-墙-砖','AI建模::宿舍::墙体']or not isinstance(o.Geometry,G.Brep):continue
 old=o.Geometry;before=size(old);g=old.DuplicateBrep();merged=g.MergeCoplanarFaces(.001,.000001);g.Compact();mbytes=size(g);shrink=g.Faces.ShrinkFaces();g.Compact();after=size(g);row={'id':str(o.Attributes.ObjectId),'layer':l,'name':o.Attributes.Name,'before_faces':old.Faces.Count,'after_faces':g.Faces.Count,'before_bytes':before,'after_merge_bytes':mbytes,'after_shrink_bytes':after,'merged':merged,'shrink_success':shrink,'accepted':False}
 if after<before and invariants(old,g):
  ok,d,n=surface_checks(old,g);row.update(max_deviation=d,surface_checks=n)
  if ok:
   a=o.Attributes.Duplicate();assert S.Objects.Delete(a.ObjectId);assert S.Objects.Add(g,a)==a.ObjectId;row['accepted']=True;replaced.append(row['id'])
 wall_results.append(row);(W/'wall-results-progress.json').write_text(json.dumps(wall_results,ensure_ascii=False));(W/'progress.json').write_text(json.dumps({'stage':'wall','tested':len(wall_results),'accepted':len(replaced)}))
wallfile=write(S,'20261201-墙体合并收缩-测试版.3dm');(W/'wall-test.json').write_text(json.dumps({'source':A,'results':wall_results,'replaced':replaced,'file':wallfile},ensure_ascii=False,indent=2))

# Test B: translation-identical AI components; no rotation/scaling/approximate clustering, no definition member changes.
buckets=defaultdict(list);families=[]
for i,o in enumerate(F.Objects):
 a=o.Attributes;g=o.Geometry;l=F.AllLayers.FindIndex(a.LayerIndex).FullPath
 if not l.startswith('AI建模::')or a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject or not isinstance(g,(G.Brep,G.Extrusion))or not g.IsValid:continue
 bb=g.GetBoundingBox(True);d=bb.Diagonal;style=(str(a.ColorSource),a.ObjectColor.ToArgb(),str(a.MaterialSource),a.MaterialIndex,str(a.PlotColorSource),a.PlotColor.ToArgb(),str(a.PlotWeightSource),a.PlotWeight,a.WireDensity)
 key=(l,g.GetType().Name,round(d.X,3),round(d.Y,3),round(d.Z,3),style);ng=g.Duplicate();origin=bb.Min;ng.Transform(G.Transform.Translation(-origin.X,-origin.Y,-origin.Z));nb=brep(ng);match=None
 for family in buckets[key]:
  if family['brep'].IsDuplicate(nb,tol):match=family;break
 if match is None:
  match={'geometry':ng,'brep':nb,'members':[],'layer':l,'geometry_bytes':size(ng)};buckets[key].append(match);families.append(match)
 match['members'].append({'id':str(a.ObjectId),'origin':list(origin)})
 if i%300==0:(W/'progress.json').write_text(json.dumps({'stage':'block scan','index':i,'families':len(families)}))
# Block headers/definition metadata can cost more than tiny extrusions, so require meaningful estimated savings.
selected=[f for f in families if len(f['members'])>=2 and(len(f['members'])-1)*f['geometry_bytes']-len(f['members'])*300>1500]
B=Rhino.FileIO.File3dm.Read(source);group_records=[]
for i,fam in enumerate(selected):
 rep=F.Objects.FindId(System.Guid(fam['members'][0]['id']));at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=rep.Attributes.LayerIndex;at.WireDensity=rep.Attributes.WireDensity;at.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;at.MaterialSource=Rhino.DocObjects.ObjectMaterialSource.MaterialFromParent;name='TEST_REUSE_'+str(i+1).zfill(3)+'_'+fam['layer'].split('::')[-1]
 ix=B.AllInstanceDefinitions.Add(name,'Translation-identical test component; original per-instance metadata retained',G.Point3d.Origin,System.Array[G.GeometryBase]([fam['geometry']]),System.Array[Rhino.DocObjects.ObjectAttributes]([at]));assert ix>=0;definition=next(d for d in B.AllInstanceDefinitions if d.Name==name);did=System.Guid(str(definition.Id));defmembers=list(definition.GetObjectIds());assert len(defmembers)==1
 record={'name':name,'definition_id':str(did),'member_geometry_id':str(defmembers[0]),'layer':fam['layer'],'count':len(fam['members']),'source_geometry_bytes':fam['geometry_bytes'],'instances':[]}
 for m in fam['members']:
  old=F.Objects.FindId(System.Guid(m['id']));attrs=old.Attributes.Duplicate();xf=G.Transform.Translation(*m['origin']);inst=G.InstanceReferenceGeometry(did,xf);assert B.Objects.Delete(attrs.ObjectId);assert B.Objects.AddInstanceObject(inst,attrs)==attrs.ObjectId;record['instances'].append(m)
 group_records.append(record)
blockfile=write(B,'20261201-重复组件图块复用-测试版.3dm');(W/'block-test.json').write_text(json.dumps({'source':A,'families_scanned':len(families),'reused_families':group_records,'file':blockfile},ensure_ascii=False,indent=2))
print({'wall_test':wallfile,'walls_tested':len(wall_results),'walls_accepted':len(replaced),'block_test':blockfile,'block_families':len(selected),'instances_replaced':sum(len(f['members'])for f in selected)})
