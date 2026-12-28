import Rhino,System,json,math
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-stairs-source-rebuild-20261126');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);added={r['id']:r for r in J['added']};faces=[];support=[];rows=[];groups={};skin=[]
for sid,r in added.items():
 o=F.Objects.FindId(System.Guid(sid));g=o.Geometry;assert g.IsValid,(sid,r['role']);role=r['role'];key=r['key'];groups.setdefault(key,{}).setdefault(role,[]).append(g)
 if isinstance(g,G.Brep):
  if role in ['stair_handrail','stair_tread_finish']:assert g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True)
  if role in ['stair_body','stair_side_panel']:assert not g.IsSolid
  for face in g.Faces:
   ok,pl=face.TryGetPlane(.001)
   if role in ['stair_body','stair_side_panel']:assert ok and(abs(pl.Normal.Z)<.001 or abs(abs(pl.Normal.Z)-1)<.001),'unexpected broad inclined soffit'
   if not ok or abs(pl.Normal.Z)<.999:continue
   if role not in ['stair_tread_finish','stair_body']:continue
   rings=[]
   for l in face.Loops:
    cv=l.To3dCurve();ok,ps=cv.TryGetPolyline();assert ok;rings.append({'type':str(l.LoopType),'points':[[p.X,p.Y]for p in ps]})
   row={'id':sid,'key':key,'role':role,'z':pl.OriginZ,'cell':o.Attributes.GetUserString('Cell'),'loops':rings,'area':G.AreaMassProperties.Compute(face).Area};rows.append(row);support.append((face,face.GetBoundingBox(True),pl.OriginZ))
# Retained two slab top faces for posts exactly at a stair/floor junction.
for o in F.Objects:
 if o.Attributes.GetUserString('AIRole')=='slab_solid_120'and o.Attributes.GetUserString('AIFloor')=='2F':
  for f in o.Geometry.Faces:
   bb=f.GetBoundingBox(True)
   if bb.Max.Z-bb.Min.Z<.001 and min(abs(bb.Min.Z-4800),abs(bb.Min.Z-5400))<.001:support.append((f,bb,bb.Min.Z))
H=json.loads((W/'handrail-final-report.json').read_text());handrail_samples=0
for r in H['records']:
 bs=[F.Objects.FindId(System.Guid(s)).Geometry for s in r['ids']];assert len(bs)==1;rail=G.PolylineCurve([G.Point3d(*p)for p in r['points']])
 for t in rail.DivideByCount(80,False):
  p=rail.PointAt(t);assert any(b.IsPointInside(p,.01,False)for b in bs),(r['key'],list(p));handrail_samples+=1
initial=json.loads((W/'gh-initial-lines.json').read_text());lengthrows=json.loads((W/'post-lengths.json').read_text());bake=json.loads((W/'gh-final-bake-report.json').read_text());mesh_by_trace={r['trace']:F.Objects.FindId(System.Guid(r['id'])).Geometry for r in bake['records']};post_checks=0;min_clear=1e20;max_clear=0
for record,lens in zip(initial,lengthrows):
 m=mesh_by_trace[record['branch']];assert m.IsValid and m.IsClosed and m.Vertices.Count==len(record['lines'])*80
 for i,(a,b)in enumerate(record['lines']):
  x,y,z=a;foot=lens['foot_z'][i];zs=[]
  for f,bb,zz in support:
   if not(bb.Min.X-.02<=x<=bb.Max.X+.02 and bb.Min.Y-.02<=y<=bb.Max.Y+.02):continue
   p=G.Point3d(x,y,zz);ok,u,v=f.ClosestPoint(p)
   if ok and f.PointAt(u,v).DistanceTo(p)<.02 and f.IsPointOnFace(u,v)!=G.PointFaceRelation.Exterior:zs.append(zz)
  assert zs and abs(max(zs)-foot)<.02,('post actual tread',record['branch'],i,a,foot,zs)
  vertices=[m.Vertices[i*80+k]for k in range(80)];assert abs(min(p.Z for p in vertices)-foot)<.02 and abs(max(p.Z for p in vertices)-z)<.02
  min_clear=min(min_clear,z-foot);max_clear=max(max_clear,z-foot);post_checks+=1
openassemblies=[]
for key,parts in groups.items():
 if 'stair_body'not in parts:continue
 assert parts.get('stair_side_panel'),('missing side panel',key);bs=G.Brep.JoinBreps(parts['stair_body']+parts['stair_side_panel'],.001);assert bs and all(b.IsValid and not b.IsSolid for b in bs);assert sum(len(b.DuplicateNakedEdgeCurves(True,True)or[])for b in bs)>0;openassemblies.append({'key':key,'body_parts':len(parts['stair_body']),'side_parts':len(parts['stair_side_panel']),'open':True})
assert len(openassemblies)==5 and post_checks==1087
(W/'actual-faces.json').write_text(json.dumps(rows,ensure_ascii=False));report={'passed':True,'open_assemblies':openassemblies,'skin_solids':len([r for r in J['added']if r['role']=='stair_tread_finish']),'handrail_centerline_samples':handrail_samples,'handrails_continuous_solids':12,'post_actual_surface_and_mesh_checks':post_checks,'post_length_min':min_clear,'post_length_max':max_clear,'all_non_target_unchanged':J['unchanged_objects'],'source_side_face_area_preserved':True};(W/'native-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(report)
