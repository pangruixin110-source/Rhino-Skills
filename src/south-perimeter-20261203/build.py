import Rhino, System, json, hashlib, collections
from pathlib import Path
from System.Drawing import Color

G=Rhino.Geometry
W=Path('.//artifacts/south-perimeter-20261203')
base=Path.home()/'Desktop/rhino建模文件/南方某小学/20261202-运动场分区及宿舍重建-第3次修改-Rhino8.3dm'
candidate=W/'perimeter-candidate.3dm'
assert not candidate.exists()
assert hashlib.sha256(base.read_bytes()).hexdigest()=='1102f43b4030bee7fc39dc6f0494fdc5d24386c80c1eddb7269e0accd031dfba'
f=Rhino.FileIO.File3dm.Read(str(base))
plan=json.loads((W/'plan.json').read_text())
tol=.001

def layer(name,parent,color):
    l=Rhino.DocObjects.Layer()
    l.Name=name
    l.ParentLayerId=parent
    l.Color=color
    l.Id=System.Guid.NewGuid()
    f.AllLayers.Add(l)
    return next(k for k in f.AllLayers if k.Id==l.Id)
root=next(l for l in f.AllLayers if l.FullPath=='AI建模')
concrete=Color.FromArgb(181,178,169)
steel=Color.FromArgb(75,84,92)
parent=layer('景观围墙',root.Id,concrete)
layers={}
for kind in ('实墙或基座','柱墩','横框','金属竖杆'):
    layers[kind]=layer(kind,parent.Id,steel if kind in ('横框','金属竖杆') else concrete)
def curve(points):
    return G.PolylineCurve(points+[points[0]])
def solid(row):
    pts=row['xy']
    low=row['low'];high=row['high']
    x0,y0=pts[0]
    z0=low[0]
    ap=[G.Point3d(x-x0,y-y0,z-z0) for (x,y),z in zip(pts,low)]
    bp=[G.Point3d(x-x0,y-y0,z-z0) for (x,y),z in zip(pts,high)]
    if max(low)-min(low)<1e-7 and max(high)-min(high)<1e-7:
        c=curve(ap)
        if c.ClosedCurveOrientation(G.Plane.WorldXY)==G.CurveOrientation.Clockwise:c.Reverse()
        e=G.Extrusion.Create(c,high[0]-low[0],True)
        assert e and e.IsValid and e.IsSolid
        assert e.Transform(G.Transform.Translation(x0,y0,z0-e.GetBoundingBox(True).Min.Z))
        return e
    faces=[]
    for ps in [ap,bp]:
        cap=G.Brep.CreatePlanarBreps(curve(ps),tol)
        assert cap and len(cap)==1
        faces.append(cap[0])
    for i in range(len(ap)):
        j=(i+1)%len(ap)
        if ap[i].DistanceTo(ap[j])<tol: continue
        face=G.Brep.CreateFromCornerPoints(ap[i],ap[j],bp[j],bp[i],tol)
        assert face is not None
        faces.append(face)
    merged=G.Brep.JoinBreps(faces,tol)
    assert merged and len(merged)==1 and merged[0].IsSolid and merged[0].IsValid,(row,len(merged or []))
    g=merged[0]
    if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
    assert not g.DuplicateNakedEdgeCurves(True,True)
    assert g.Transform(G.Transform.Translation(x0,y0,z0))
    return g
ids={}
counts=collections.Counter()
for i,row in enumerate(plan['solids']):
    side,kind=row['side'],row['kind']
    counts[side,kind]+=1
    a=Rhino.DocObjects.ObjectAttributes()
    a.Name=f"{side} {kind} {counts[side,kind]:03d}"
    a.LayerIndex=layers[kind].Index
    a.WireDensity=-1
    a.SetUserString('SourceDrawing',plan['source'])
    a.SetUserString('FenceSection',side)
    try: g=solid(row)
    except Exception:
        (W/'failed-row.json').write_text(json.dumps(dict(index=i,row=row),ensure_ascii=False))
        raise
    sid=f.Objects.AddExtrusion(g,a) if isinstance(g,G.Extrusion) else f.Objects.AddBrep(g,a)
    assert sid!=System.Guid.Empty
    ids[str(sid)]=i
assert f.Write(str(candidate),8)
(W/'build-report.json').write_text(json.dumps(dict(ids=ids,counts={f'{a} / {b}':n for (a,b),n in counts.items()}),ensure_ascii=False,indent=2))
result=dict(new=len(ids),path=str(candidate))
