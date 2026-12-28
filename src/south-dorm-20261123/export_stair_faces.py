import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';f=Rhino.FileIO.File3dm.Read(R+'宿舍重建-墙及楼梯.3dm');rows=[]
for o in f.Objects:
 a=o.Attributes
 if a.GetUserString('AIRole')!='stair_solid':continue
 g=o.Geometry;u=a.GetUserStrings();row={'id':str(a.ObjectId),'name':a.Name,'us':{k:u[k]for k in u.AllKeys},'faces':[],'diagonal_edges':[]}
 for face in g.Faces:
  ok,plane=face.TryGetPlane(.01)
  if not ok:continue
  nz=plane.Normal.Z*(-1 if face.OrientationIsReversed else 1)
  if nz<.9:continue
  loops=[]
  for l in face.Loops:
   c=l.To3dCurve();segs=c.DuplicateSegments()or[c];ps=[[s.PointAtStart.X,s.PointAtStart.Y,s.PointAtStart.Z]for s in segs];ps.append(ps[0]);loops.append(ps)
  am=G.AreaMassProperties.Compute(face);row['faces'].append({'z':plane.Origin.Z,'area':am.Area,'loops':loops,'centroid':[am.Centroid.X,am.Centroid.Y,am.Centroid.Z]})
 for e in g.Edges:
  p=e.PointAtStart;q=e.PointAtEnd
  if abs(p.Z-q.Z)>.01 and ((p.X-q.X)**2+(p.Y-q.Y)**2)**.5>5:row['diagonal_edges'].append([[p.X,p.Y,p.Z],[q.X,q.Y,q.Z]])
 rows.append(row)
json.dump(rows,open(R+'stair-surfaces.json','w'),ensure_ascii=False,indent=2);result={'stairs':len(rows)}
