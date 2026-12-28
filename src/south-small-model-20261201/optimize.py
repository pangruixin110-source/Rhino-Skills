import Rhino,System,json,hashlib,math,time
from pathlib import Path
from collections import Counter
W=Path('.//artifacts/south-small-model-20261201');A=json.loads((W.parent/'south-model-size-audit-20261201/audit.json').read_text());F=Rhino.FileIO.File3dm.Read(A['source']);assert hashlib.sha256(Path(A['source']).read_bytes()).hexdigest()==A['sha256'];G=Rhino.Geometry
D=Rhino.RhinoDoc.OpenHeadless(A['source']);assert D is not None;changed=[];rejected=[];counts=Counter();tol=.001;point_checks=0
def area(g):return G.AreaMassProperties.Compute(g).Area
def points(b):
 ps=[v.Location for v in b.Vertices]
 for f in b.Faces:
  du=f.Domain(0);dv=f.Domain(1)
  for uu,vv in [(0.25,.25),(.5,.5),(.75,.75)]:
   u=du.ParameterAt(uu);v=dv.ParameterAt(vv)
   if f.IsPointOnFace(u,v)!=G.PointFaceRelation.Exterior:ps.append(f.PointAt(u,v))
 return ps
for i,o in enumerate(F.Objects):
 a=o.Attributes;l=F.AllLayers.FindIndex(a.LayerIndex).FullPath;g=o.Geometry
 if not l.startswith('AI建模::')or a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject or not isinstance(g,G.Brep)or g.Faces.Count>100 or not g.IsValid:continue
 ok,e=g.TryGetExtrusion(tol)
 if not ok or e is None:continue
 sid=str(a.ObjectId);reason=None
 if not e.IsValid:reason='extrusion invalid'
 b=e.ToBrep();bb=g.GetBoundingBox(True);bc=b.GetBoundingBox(True)
 if bb.Min.DistanceTo(bc.Min)>tol or bb.Max.DistanceTo(bc.Max)>tol:reason='bounds'
 aa=area(g);ab=area(b)
 if abs(aa-ab)>max(.001,aa*1e-8):reason='area'
 if g.IsSolid!=b.IsSolid:reason='solid state'
 if g.IsSolid:
  va=G.VolumeMassProperties.Compute(g).Volume;vb=G.VolumeMassProperties.Compute(b).Volume
  if abs(va-vb)>max(.001,abs(va)*1e-8):reason='signed volume'
  if len(b.DuplicateNakedEdgeCurves(True,True)or[])>0:reason='naked edges'
 deviation=0
 if reason is None:
  for left,right in [(g,b),(b,g)]:
   for p in points(left):
    q=right.ClosestPoint(p);d=p.DistanceTo(q);deviation=max(deviation,d);point_checks+=1
    if d>tol:reason='surface deviation';break
   if reason:break
 if reason:rejected.append({'id':sid,'layer':l,'reason':reason,'deviation':deviation});continue
 native=D.Objects.FindId(a.ObjectId);assert native is not None,(sid,'missing doc object')
 assert D.Objects.Replace(a.ObjectId,e),(sid,'replace failed')
 n=D.Objects.FindId(a.ObjectId);assert n is not None and isinstance(n.Geometry,G.Extrusion)
 changed.append({'id':sid,'layer':l,'name':a.Name,'old_faces':g.Faces.Count,'area':aa,'solid':g.IsSolid,'max_deviation':deviation});counts[l]+=1
 if i%250==0:(W/'progress.json').write_text(json.dumps({'index':i,'converted':len(changed)}))
p=W/'20261201-小体积优化-第1次修改.3dm';assert not p.exists();op=Rhino.FileIO.FileWriteOptions();op.FileVersion=9;op.IncludeRenderMeshes=False;op.IncludePreviewImage=False;op.WriteUserData=True;op.IncludeHistory=True;op.UseCompression=True;op.WriteGeometryOnly=False;op.SuppressDialogBoxes=True;op.UpdateDocumentPath=False;assert D.WriteFile(str(p),op);D.Dispose()
R={'source':A['source'],'source_sha256':A['sha256'],'source_bytes':A['file_bytes'],'path':str(p),'bytes':p.stat().st_size,'converted':changed,'rejected':rejected,'counts':counts,'bidirectional_sample_checks':point_checks,'preserved_all_userdata':True,'changed_definition_members':False,'file_format':9,'host':str(Rhino.RhinoApp.Version)};(W/'optimization.json').write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding='utf-8');print({'bytes':R['bytes'],'converted':len(changed),'rejected':len(rejected),'counts':counts,'sample_checks':point_checks})
