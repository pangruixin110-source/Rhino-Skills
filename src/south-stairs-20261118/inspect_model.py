import Rhino,json
R='.//artifacts/south-stairs-20261118/';rows=[]
S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True
for o in doc.Objects.GetObjectList(S):
 if o.IsInstanceDefinitionGeometry:continue
 a=o.Attributes;g=o.Geometry;b=g.GetBoundingBox(True);layer=doc.Layers[a.LayerIndex].FullPath
 row={'id':str(o.Id),'layer':layer,'role':a.GetUserString('AIRole'),'floor':a.GetUserString('AIFloor'),'bbox':[b.Min.X,b.Min.Y,b.Min.Z,b.Max.X,b.Max.Y,b.Max.Z]}
 if a.GetUserString('AIRole')=='wall_solid':
  z=b.Min.Z+min(100,(b.Max.Z-b.Min.Z)/2);ok,cs,pts=Rhino.Geometry.Intersect.Intersection.BrepPlane(g,Rhino.Geometry.Plane(Rhino.Geometry.Point3d(0,0,z),Rhino.Geometry.Vector3d.ZAxis),.01);polys=[]
  for c in cs or []:
   ts=c.DivideByCount(max(3,min(1000,int(c.GetLength()/100))),True)
   if ts:polys.append([[c.PointAt(t).X,c.PointAt(t).Y] for t in ts])
  row['sections']=polys
 rows.append(row)
json.dump(rows,open(R+'model-analysis.json','w'),ensure_ascii=False);result={'objects':len(rows),'walls':sum(x['role']=='wall_solid' for x in rows)}
