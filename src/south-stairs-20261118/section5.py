import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';f=Rhino.FileIO.File3dm.Read(R+'邮件原件-只读备份.3dm');plane=G.Plane(G.Point3d(0,0,16000),G.Vector3d.ZAxis);rows=[]
for o in f.Objects:
 g=o.Geometry;b=g.GetBoundingBox(True)
 if b.Min.Z>=16000 or b.Max.Z<=16000:continue
 cs=[]
 if isinstance(g,G.Brep):
  ok,curves,pts=G.Intersect.Intersection.BrepPlane(g,plane,.01);cs=curves or []
 elif isinstance(g,G.Extrusion):
  ok,curves,pts=G.Intersect.Intersection.BrepPlane(g.ToBrep(),plane,.01);cs=curves or []
 elif isinstance(g,G.Mesh):cs=[G.PolylineCurve(p) for p in (G.Intersect.Intersection.MeshPlane(g,plane) or [])]
 else:continue
 for c in cs:
  ts=c.DivideByCount(max(1,min(2000,int(c.GetLength()/100))),True)
  if ts:rows.append({'layer':f.Layers[o.Attributes.LayerIndex].FullPath,'id':str(o.Attributes.ObjectId),'points':[[c.PointAt(t).X,c.PointAt(t).Y] for t in ts],'closed':c.IsClosed})
json.dump(rows,open(R+'actual-section5.json','w'),ensure_ascii=False);result={'section_curves':len(rows)}
