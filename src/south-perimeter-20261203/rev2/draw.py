from pathlib import Path
import json,hashlib,collections
import Rhino,System
from System.Drawing import Color
W=Path('.//artifacts/south-perimeter-20261203')
R=W/'rev2'
publication=json.loads((W/'publication.json').read_text())
base=Path(publication['path'])
assert hashlib.sha256(base.read_bytes()).hexdigest()==publication['sha256']
assert Path(doc.Path)==base
plan=json.loads((R/'lines.json').read_text())
G=Rhino.Geometry
f=Rhino.FileIO.File3dm.Read(str(base))
mesh=f.Objects.FindId(System.Guid(plan['mesh'])).Geometry
l=Rhino.DocObjects.Layer()
l.Id=System.Guid.NewGuid()
l.ParentLayerId=next(x.Id for x in f.AllLayers if x.FullPath=='AI建模::景观围墙')
l.Name='铝拉网分隔线'
l.Color=Color.FromArgb(75,84,92)
f.AllLayers.Add(l)
li=next(x.Index for x in f.AllLayers if x.Id==l.Id)
added={}
counts=collections.Counter()
for row in plan['lines']:
    face=mesh.Faces[row['face']]
    trimmed=face.DuplicateFace(False)
    x,y,z=row['a']
    plane=G.Plane(G.Point3d(x,y,z),G.Vector3d.XAxis)
    ok,curves,points=G.Intersect.Intersection.BrepPlane(trimmed,plane,.001)
    assert ok and curves,(row,ok)
    candidates=G.Curve.JoinCurves(curves,.01)
    spans=[c for c in candidates if abs(c.GetBoundingBox(True).Max.Z-c.GetBoundingBox(True).Min.Z-6000)<.02]
    assert len(spans)==1,(row,[str(c.GetBoundingBox(True)) for c in candidates])
    line=spans[0]
    assert line.IsValid
    a=Rhino.DocObjects.ObjectAttributes()
    a.LayerIndex=li
    side=row['side']
    counts[side]+=1
    a.Name=f'{side}铝拉网分隔线 {counts[side]:02d}'
    a.SetUserString('ExistingMeshGUID',plan['mesh'])
    a.SetUserString('MeshFace',str(row['face']))
    a.SetUserString('DivisionSource',row['source'])
    sid=f.Objects.AddCurve(line,a)
    assert sid!=System.Guid.Empty
    added[str(sid)]=row
candidate=R/'candidate.3dm'
assert not candidate.exists() and f.Write(str(candidate),8)

x=Rhino.FileIO.File3dm.Read(str(base))
y=Rhino.FileIO.File3dm.Read(str(candidate))
assert y.ArchiveVersion==80
old={str(o.Attributes.ObjectId):o for o in x.Objects}
new={str(o.Attributes.ObjectId):o for o in y.Objects}
assert new.keys()==old.keys()|added.keys()
def attr(at):
 u=at.GetUserStrings()
 return at.LayerIndex,at.Name,at.Mode,at.ObjectColor.ToArgb(),at.ColorSource,at.MaterialIndex,at.MaterialSource,at.LinetypeIndex,at.WireDensity,list(at.GetGroupList() or []),{k:u[k] for k in u.AllKeys}
bad=[]
for sid,o in old.items():
 n=new[sid];g,h=o.Geometry,n.Geometry
 same=g.DataCRC(0)==h.DataCRC(0)
 if not same and isinstance(g,G.InstanceReferenceGeometry) and isinstance(h,G.InstanceReferenceGeometry):
  same=g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,j]==h.Xform[i,j] for i in range(4) for j in range(4))
 if not(same and attr(o.Attributes)==attr(n.Attributes)):bad.append(sid)
assert not bad,bad[:10]
orig_layers={k.Id:k.DataCRC(0) for k in x.AllLayers};new_layers={k.Id:k.DataCRC(0) for k in y.AllLayers}
assert len(new_layers)==len(orig_layers)+1 and all(new_layers[k]==v for k,v in orig_layers.items())
defs=lambda a:{str(d.Id):(d.Name,list(d.GetObjectIds())) for d in a.AllInstanceDefinitions}
assert defs(x)==defs(y)
for sid,row in added.items():
    c=new[sid].Geometry
    face=new[plan['mesh']].Geometry.Faces[row['face']]
    for t in (0,.25,.5,.75,1):
        p=c.PointAtNormalizedLength(t)
        ok,u,v=face.ClosestPoint(p)
        assert ok and face.PointAt(u,v).DistanceTo(p)<.02,(sid,t,face.PointAt(u,v).DistanceTo(p))
        assert abs(p.X-row['a'][0])<.01
result=dict(archive_version=80,original_objects=len(old),new_curves=dict(counts),ids=added,mesh=plan['mesh'],passed=True)
(R/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
