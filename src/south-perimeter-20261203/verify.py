import Rhino,json,hashlib,collections
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-perimeter-20261203')
base=Path.home()/'Desktop/rhino建模文件/南方某小学/20261202-运动场分区及宿舍重建-第3次修改-Rhino8.3dm'
candidate=W/'perimeter-candidate.3dm'
report=json.loads((W/'build-report.json').read_text())
plan=json.loads((W/'plan.json').read_text())
a=Rhino.FileIO.File3dm.Read(str(base));b=Rhino.FileIO.File3dm.Read(str(candidate))
assert b.ArchiveVersion==80
old={str(o.Attributes.ObjectId):o for o in a.Objects}
new={str(o.Attributes.ObjectId):o for o in b.Objects}
assert old.keys()<=new.keys()
assert new.keys()-old.keys()==set(report['ids'])
def attr(at):
 u=at.GetUserStrings()
 return at.LayerIndex,at.Name,at.Mode,at.ObjectColor.ToArgb(),at.ColorSource,at.MaterialIndex,at.MaterialSource,at.LinetypeIndex,at.WireDensity,list(at.GetGroupList() or []),{k:u[k] for k in u.AllKeys}
failed=[]
for sid,o in old.items():
 n=new[sid];g,h=o.Geometry,n.Geometry
 same=g.DataCRC(0)==h.DataCRC(0)
 if not same and isinstance(g,G.InstanceReferenceGeometry) and isinstance(h,G.InstanceReferenceGeometry):
  same=g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,j]==h.Xform[i,j] for i in range(4) for j in range(4))
 if not (same and attr(o.Attributes)==attr(n.Attributes)):failed.append(['baseline',sid])
la={str(l.Id):l.DataCRC(0) for l in a.AllLayers};lb={str(l.Id):l.DataCRC(0) for l in b.AllLayers}
assert all(lb.get(k)==v for k,v in la.items()),'baseline layer changed'
defs=lambda f:{str(d.Id):(d.Name,list(d.GetObjectIds())) for d in f.AllInstanceDefinitions}
assert defs(a)==defs(b)
bounds=G.BoundingBox.Empty
for sid,idx in report['ids'].items():
 row=plan['solids'][idx];g=new[sid].Geometry
 bb=g.GetBoundingBox(True);bounds.Union(bb)
 xx,yy=zip(*row['xy'])
 expected=[min(xx),min(yy),min(row['low']),max(xx),max(yy),max(row['high'])]
 got=[bb.Min.X,bb.Min.Y,bb.Min.Z,bb.Max.X,bb.Max.Y,bb.Max.Z]
 if not(g.IsSolid and g.IsValid and max(abs(x-y) for x,y in zip(expected,got))<.02):failed.append(['solid/bounds',idx,expected,got])
 if isinstance(g,G.Brep) and (g.DuplicateNakedEdgeCurves(True,True) or []):failed.append(['naked edge',idx])
 sha=None
result=dict(archive_version=b.ArchiveVersion,existing=len(old),added=len(report['ids']),new_layers=len(lb)-len(la),definitions=len(defs(b)),failed=failed,
            bbox=[str(bounds.Min),str(bounds.Max)])
(W/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
assert not failed,failed[:6]
