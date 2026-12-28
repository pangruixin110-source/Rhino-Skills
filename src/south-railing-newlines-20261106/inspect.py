import Rhino,json
from pathlib import Path
out=Path('.//artifacts/south-railing-newlines-20261106');rows=[]
for o in doc.Objects:
 g=o.Geometry;b=g.GetBoundingBox(True)
 a={'id':str(o.Id),'type':g.GetType().Name,'layer':doc.Layers[o.Attributes.LayerIndex].FullPath,'name':o.Attributes.Name,'hidden':o.IsHidden,'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]],'user':str(o.Attributes.GetUserStrings())}
 if isinstance(g,Rhino.Geometry.Curve):
  a.update(length=g.GetLength(),start=[g.PointAtStart.X,g.PointAtStart.Y,g.PointAtStart.Z],end=[g.PointAtEnd.X,g.PointAtEnd.Y,g.PointAtEnd.Z],closed=g.IsClosed)
  ok,poly=g.TryGetPolyline()
  if ok:a['poly']=[[p.X,p.Y,p.Z] for p in poly]
 if isinstance(g,Rhino.Geometry.Brep):a.update(faces=g.Faces.Count,solid=g.IsSolid,valid=g.IsValid)
 rows.append(a)
(out/'source-inspection.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));result={'objects':len(rows),'layers':[l.FullPath for l in doc.Layers]}
