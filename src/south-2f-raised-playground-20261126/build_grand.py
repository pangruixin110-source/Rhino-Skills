import Rhino,System,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-2f-raised-playground-20261126');J=json.loads((W/'grand-surfaces.json').read_text());B=J['basis'];O=B['O'];U=B['U'];V=B['V']
def pt(p):return G.Point3d(O[0]+U[0]*p[0]+V[0]*p[1],O[1]+U[1]*p[0]+V[1]*p[1],p[2])
bs=[];areas=[]
for f in J['faces']:
 cvs=[G.PolylineCurve([pt(p)for p in ring])for ring in [f['outer']]+f['holes']];b=G.Brep.CreatePlanarBreps(cvs,.001);assert b and len(b)==1,(f,len(b or[]));assert b[0].IsValid;bs.extend(b);areas.append(G.AreaMassProperties.Compute(b[0]).Area)
joined=G.Brep.JoinBreps(bs,.001);assert joined and all(b.IsValid and not b.IsSolid for b in joined);area=sum(G.AreaMassProperties.Compute(b).Area for b in joined);assert abs(area-sum(areas))<.1
out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters
for i,b in enumerate(joined):
 a=Rhino.DocObjects.ObjectAttributes();a.SetUserString('AIRun','south-raised-playground-20261126');a.SetUserString('AIRole','landscape_stair_surface');a.SetUserString('AIFloor','3F');a.SetUserString('StairCore','landscape-grand');a.SetUserString('Riser','160');a.SetUserString('StageZ','6200');a.Name='3F至5400操场-按新CAD开放踏面踢面';a.WireDensity=-1;out.Objects.AddBrep(b,a)
assert out.Write(str(W/'3F-new-parts.3dm'),8);rows=[]
for ob in out.Objects:
 for f in ob.Geometry.Faces:
  ok,pl=f.TryGetPlane(.001)
  if ok and abs(pl.Normal.Z)>.999:
   rings=[]
   for loop in f.Loops:
    ok,p=loop.To3dCurve().TryGetPolyline();assert ok;rings.append({'type':str(loop.LoopType),'points':[[q.X,q.Y]for q in p]})
   rows.append({'z':pl.OriginZ,'loops':rings})
(W/'3F-actual-faces.json').write_text(json.dumps(rows));print({'objects':len(joined),'horizontal_faces':len(rows),'all_faces':sum(b.Faces.Count for b in joined),'area':area,'valid_open':True})
