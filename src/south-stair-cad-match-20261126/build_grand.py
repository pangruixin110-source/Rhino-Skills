import Rhino,System,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-stair-cad-match-20261126');J=json.loads((W/'grand-surfaces.json').read_text());B=J['basis'];O=B['O'];U=B['U'];V=B['V']
def pt(p):return G.Point3d(O[0]+U[0]*p[0]+V[0]*p[1],O[1]+U[1]*p[0]+V[1]*p[1],p[2])
bs=[];areas=[]
for f in J['faces']:
 cvs=[G.PolylineCurve([pt(p)for p in ring])for ring in [f['outer']]+f['holes']];b=G.Brep.CreatePlanarBreps(cvs,.001);assert b and len(b)==1,(f,len(b or[]));assert b[0].IsValid;bs.extend(b);areas.append(G.AreaMassProperties.Compute(b[0]).Area)
joined=G.Brep.JoinBreps(bs,.001);assert joined and all(b.IsValid and not b.IsSolid for b in joined);area=sum(G.AreaMassProperties.Compute(b).Area for b in joined);assert abs(area-sum(areas))<.1
base=Rhino.FileIO.File3dm.Read('.//artifacts/south-lower-teaching-walls-20261126/20261126-宿舍下部一二层教学楼墙体补全-第3次修改.3dm');olds=[o for o in base.Objects if o.Attributes.GetUserString('AIRole')=='landscape_stair_surface'and o.Attributes.GetUserString('AIFloor')=='3F'];assert len(olds)==1
out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters
ids=[]
for i,b in enumerate(joined):
 a=olds[0].Attributes.Duplicate();a.ObjectId=olds[0].Id if i==0 else System.Guid.NewGuid();a.SetUserString('AIRun','south-stair-cad-match-20261126');a.SetUserString('Method','exact CAD cells; open treads and risers; no bottom or side caps');a.SetUserString('Riser','190');a.SetUserString('StageZ','5750');a.SetUserString('ApronSubdivisions','8 coplanar CAD platform seams');out.Objects.AddBrep(b,a);ids.append(str(a.ObjectId))
assert out.Write(str(W/'3F-corrected-parts.3dm'),8);rows=[]
for ob in out.Objects:
 for f in ob.Geometry.Faces:
  ok,pl=f.TryGetPlane(.001)
  if ok and abs(pl.Normal.Z)>.999:
   rings=[]
   for loop in f.Loops:
    ok,p=loop.To3dCurve().TryGetPolyline();assert ok;rings.append({'type':str(loop.LoopType),'points':[[q.X,q.Y]for q in p]})
   rows.append({'z':pl.OriginZ,'loops':rings})
(W/'3F-actual-faces.json').write_text(json.dumps(rows));report={'objects':len(joined),'horizontal_faces':len(rows),'all_faces':sum(b.Faces.Count for b in joined),'area_before_join':sum(areas),'area_after_join':area,'valid':True,'open':True,'ids':ids,'old_ids':[str(o.Id)for o in olds]};(W/'3F-build-report.json').write_text(json.dumps(report,indent=2));print(report)
