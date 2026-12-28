import Rhino,json
W='.//artifacts/south-dorm-fix-20261123/';J=json.load(open(W+'build-report.json'));f=Rhino.FileIO.File3dm.Read(J['full']);b=next(o.Geometry for o in f.Objects if str(o.Attributes.ObjectId)==J['walls'][0]);coplanar=[];count=0
for e in b.Edges:
 a=list(e.AdjacentFaces())
 if len(a)!=2:continue
 ok,p=b.Faces[a[0]].TryGetPlane(.01);ok2,q=b.Faces[a[1]].TryGetPlane(.01);assert ok and ok2;count+=1
 if Rhino.Geometry.Vector3d.CrossProduct(p.Normal,q.Normal).Length<1e-8 and abs(p.DistanceTo(q.Origin))<.01:coplanar.append(e.EdgeIndex)
result={'edges_checked':count,'coplanar_internal_edges':len(coplanar),'indices':coplanar};json.dump(result,open(W+'seam-check.json','w'),indent=2)
