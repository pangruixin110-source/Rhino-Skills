import Rhino,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-stair-cad-match-20261126');F=Rhino.FileIO.File3dm.Read(str(W/'1F-corrected-parts.3dm'));rows=[]
for o in F.Objects:
 for face in o.Geometry.Faces:
  ok,pl=face.TryGetPlane(.001)
  if ok and abs(pl.Normal.Z)>.999 and pl.OriginZ>0:
   rings=[]
   for loop in face.Loops:
    ok,p=loop.To3dCurve().TryGetPolyline();assert ok;rings.append({'type':str(loop.LoopType),'points':[[q.X,q.Y]for q in p]})
   rows.append({'z':pl.OriginZ,'loops':rings})
(W/'1F-actual-faces.json').write_text(json.dumps(rows));print('1F actual faces',len(rows))
