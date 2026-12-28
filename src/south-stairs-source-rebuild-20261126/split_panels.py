import Rhino,System,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-stairs-source-rebuild-20261126');F=Rhino.FileIO.File3dm.Read(str(W/'stairs-source-parts.3dm'));J=json.loads((W/'body-boundaries.json').read_text());out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;records=[];qa=[]
for o in F.Objects:
 a=o.Attributes;key=a.GetUserString('StairAssembly');role=a.GetUserString('AIRole')
 if role!='stair_body_with_side_panels':out.Objects.Add(o.Geometry.Duplicate(),a.Duplicate());records.append({'id':str(o.Id),'key':key,'role':role,'floor':a.GetUserString('AIFloor')});continue
 boundary=G.PolylineCurve([G.Point3d(x,y,0)for x,y in J[key]]);sides=[];bodies=[]
 for f in o.Geometry.Faces:
  ok,pl=f.TryGetPlane(.001);onedge=ok and abs(pl.Normal.Z)<.001
  if onedge:
   center=G.AreaMassProperties.Compute(f).Centroid;ok,t=boundary.ClosestPoint(G.Point3d(center.X,center.Y,0));onedge=ok and boundary.PointAt(t).DistanceTo(G.Point3d(center.X,center.Y,0))<.05
  if onedge:
   for v in f.DuplicateFace(False).Vertices:
    p=v.Location;ok,t=boundary.ClosestPoint(G.Point3d(p.X,p.Y,0))
    if not ok or boundary.PointAt(t).DistanceTo(G.Point3d(p.X,p.Y,0))>.05:onedge=False;break
  (sides if onedge else bodies).append(f.DuplicateFace(False))
 assert sides and bodies
 before=sum(G.AreaMassProperties.Compute(b).Area for b in sides);panelpieces=G.Brep.JoinBreps(sides,.001);assert panelpieces
 for b in panelpieces:
  area=G.AreaMassProperties.Compute(b).Area;b.MergeCoplanarFaces(.001,.001);assert b.IsValid and abs(G.AreaMassProperties.Compute(b).Area-area)<max(.1,area*1e-8)
 bodypieces=G.Brep.JoinBreps(bodies,.001);assert bodypieces;after=sum(G.AreaMassProperties.Compute(b).Area for b in panelpieces);assert abs(before-after)<max(.1,before*1e-8)
 for role,bs in [('stair_body',bodypieces),('stair_side_panel',panelpieces)]:
  for n,b in enumerate(bs):
   assert b.IsValid and not b.IsSolid;at=a.Duplicate();at.ObjectId=System.Guid.NewGuid();at.Name=key+'-'+role+'-'+str(n);at.SetUserString('AIRole',role);at.SetUserString('SourceBodyId',str(o.Id));sid=out.Objects.AddBrep(b,at);records.append({'id':str(sid),'key':key,'role':role,'floor':at.GetUserString('AIFloor')})
 qa.append({'assembly':key,'source_body_faces':o.Geometry.Faces.Count,'side_faces_before':len(sides),'side_pieces':len(panelpieces),'side_faces_after':sum(b.Faces.Count for b in panelpieces),'side_area_before':before,'side_area_after':after,'body_pieces':len(bodypieces)})
assert out.Write(str(W/'楼梯及侧板踏面-复核件.3dm'),8);(W/'assembly-parts-report.json').write_text(json.dumps({'records':records,'qa':qa},ensure_ascii=False,indent=2));print(qa)
