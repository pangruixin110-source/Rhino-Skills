import Rhino,System,json,math
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);faces=[];support=[];groups={};solids=0;arcs=0
for r in J['added']:
 o=F.Objects.FindId(System.Guid(r['id']));g=o.Geometry;role=r['role'];assert g.IsValid,(r['name'],'valid');key=r['key'];groups.setdefault(key,{}).setdefault(role,[]).append(g)
 if isinstance(g,G.Brep):
  if role in['slab_solid_120','landscape_ramp','raised_slab_closure','stair_solid','stair_tread_finish','stair_handrail']:assert g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True),(r['name'],'solid');solids+=1
  if role in['stair_body','stair_side_panel']:assert not g.IsSolid,(r['name'],'open')
  if key=='curved-2F':
   for e in g.Edges:
    ok,a=e.TryGetArc()
    if ok:arcs+=1
  for face in g.Faces:
   ok,pl=face.TryGetPlane(.001)
   if not ok or abs(pl.Normal.Z)<.999:continue
   rings=[]
   for l in face.Loops:
    c=l.To3dCurve();ok,p=c.TryGetPolyline()
    if not ok:p=c.ToPolyline(.01,.002,0,0).ToPolyline()
    rings.append({'type':str(l.LoopType),'points':[[q.X,q.Y]for q in p]})
   area=G.AreaMassProperties.Compute(face).Area;row={'id':r['id'],'key':key,'role':role,'floor':r['floor'],'z':pl.OriginZ,'area':area,'loops':rings};faces.append(row)
   if role in['slab_solid_120','stair_body','stair_solid','stair_tread_finish']:support.append((r,face,face.GetBoundingBox(True),pl.OriginZ))
H=json.loads((W/'handrail-final-report.json').read_text());pathfile=Rhino.FileIO.File3dm.Read(H['path']);samples=0
for r in H['records']:
 bs=[F.Objects.FindId(System.Guid(sid)).Geometry for sid in r['ids']];assert len(bs)==1;rail=pathfile.Objects.FindId(System.Guid(r['curve_id'])).Geometry
 for t in rail.DivideByCount(60,False):assert bs[0].IsPointInside(rail.PointAt(t),.02,False),(r['key'],'curveoutside');samples+=1
initial=json.loads((W/'gh-initial-lines.json').read_text());lengthrows=json.loads((W/'post-lengths.json').read_text());bake=json.loads((W/'gh-final-bake-report.json').read_text());mesh_by_trace={r['trace']:F.Objects.FindId(System.Guid(r['id'])).Geometry for r in bake['records']};keys={r['index']:r['key']for r in H['records']};postchecks=0
for record,lens in zip(initial,lengthrows):
 m=mesh_by_trace[record['branch']];assert m.IsValid and m.IsClosed and m.Vertices.Count==80*len(record['lines']);key=keys[record['branch']]
 for i,(a,b)in enumerate(record['lines']):
  x,y,z=a;expected=lens['foot_z'][i];zs=[]
  for row,face,bb,zz in support:
   use=(key.startswith('GF')and row['floor']=='GF')or(key.startswith('garden')and row['floor']=='1F')or(key.startswith('curved')and(row['key']=='curved-2F'or row['role']=='slab_solid_120'and row['floor']in['1F','2F']))or(key.startswith('grand')and(row['key']=='grand-3F'or row['role']=='slab_solid_120'and row['floor']=='2F'))
   if not use or not(bb.Min.X-.02<=x<=bb.Max.X+.02 and bb.Min.Y-.02<=y<=bb.Max.Y+.02):continue
   p=G.Point3d(x,y,zz);ok,u,v=face.ClosestPoint(p)
   if ok and face.PointAt(u,v).DistanceTo(p)<.02:
    inside=face.IsPointOnFace(u,v)!=G.PointFaceRelation.Exterior
    if not inside:
     for loop in face.Loops:
      cv=loop.To3dCurve();hit,tt=cv.ClosestPoint(p)
      if hit and cv.PointAt(tt).DistanceTo(p)<.02:inside=True;break
    if inside:zs.append(zz)
  assert zs and abs(max(zs)-expected)<.02,('postfoot',key,i,a,expected,zs)
  vs=[m.Vertices[80*i+k]for k in range(80)];assert abs(min(v.Z for v in vs)-expected)<.02 and abs(max(v.Z for v in vs)-z)<.02;postchecks+=1
opened=[]
for key,parts in groups.items():
 if 'stair_body'not in parts:continue
 assert parts.get('stair_side_panel'),('missing side',key);bs=G.Brep.JoinBreps(parts['stair_body']+parts['stair_side_panel'],.001);assert bs and all(b.IsValid and not b.IsSolid for b in bs),(key,'openjoin');nonmanifold=sum(sum(str(e.Valence)=='NonManifold'for e in b.Edges)for b in bs);assert nonmanifold==0,(key,'nonmanifold',nonmanifold);opened.append(key)
assert len(opened)==4 and postchecks==1279 and arcs>0
# Preserve the approved BG01 shaft opening through the full raised slab thickness.
BG=json.loads((W/'BG01-opening-plan.json').read_text());import sys;sys.path.append('/opt/homebrew/lib/python3.13/site-packages');from shapely.geometry import Polygon
slab=F.Objects.FindId(System.Guid(J['BG01_opening']['slab_id'])).Geometry
for p in BG['polygons']:
 xy=Polygon(p['outer'],p['holes']).representative_point();assert not slab.IsPointInside(G.Point3d(xy.x,xy.y,-3160),.001,False)
(W/'actual-faces.json').write_text(json.dumps(faces,ensure_ascii=False));report={'passed':True,'objects':F.Objects.Count,'new_objects':len(J['added']),'valid_new_solids':solids,'open_assemblies_with_side_panels':opened,'actual_arc_edges_preserved':arcs,'handrail_continuity_samples':samples,'actual_post_surface_and_mesh_checks':postchecks,'unchanged_original_objects':J['unchanged_objects'],'BG01_opening_empty':True,'layer_hierarchy_repaired':[F.AllLayers.FindId(System.Guid(s)).FullPath for s in J['repaired_layer_ids']]};(W/'native-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(report)
