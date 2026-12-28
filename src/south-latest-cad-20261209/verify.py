import Rhino,System,json,hashlib,collections,math
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-latest-cad-20261209')
J=json.loads((W/'merge-report.json').read_text()); P=json.loads((W/'solid-plan.json').read_text())
B=Path.home()/'Desktop/rhino建模文件/南方某小学/20261209-南方某小学-按CAD三图层重建墙门窗-Rhino8.3dm'
path=Path(J['path'])
b=Rhino.FileIO.File3dm.Read(str(B)); f=Rhino.FileIO.File3dm.Read(str(path))
before={str(o.Attributes.ObjectId):o for o in b.Objects};after={str(o.Attributes.ObjectId):o for o in f.Objects}
expected=set(J['walls'])|{a['id'] for a in J['panels']+J['dorm'] if not a.get('retained')}
wall_ids=set(J['walls']+J['retained_walls'])
assert f.ArchiveVersion==80 and before.keys()-after.keys()==set(J['removed_ids'])
assert all(b.Layers[before[k].Attributes.LayerIndex].FullPath.startswith('AI建模::') for k in J['removed_ids'])
assert all(f.Layers[after[k].Attributes.LayerIndex].FullPath.startswith('AI建模::') for k in expected)
olddefs={d.Id:(d.Name,list(d.GetObjectIds())) for d in b.AllInstanceDefinitions}
defs={d.Id:(d.Name,list(d.GetObjectIds())) for d in f.AllInstanceDefinitions}
assert all(defs[k]==v for k,v in olddefs.items())
assert after.keys()-before.keys()==expected|{str(i) for k,(_,ids) in defs.items() if k not in olddefs for i in ids}
def attrs(a):
 u=a.GetUserStrings()
 return (a.Name,a.LayerIndex,a.Mode,a.MaterialIndex,a.LinetypeIndex,a.ObjectColor.ToArgb(),a.ColorSource,a.MaterialSource,a.WireDensity,list(a.GetGroupList() or []),{i:u[i] for i in u.AllKeys})
for k in before.keys()&after.keys():
 a,c=before[k],after[k]
 same=a.Geometry.DataCRC(0)==c.Geometry.DataCRC(0)
 if not same and isinstance(a.Geometry,G.InstanceReferenceGeometry) and isinstance(c.Geometry,G.InstanceReferenceGeometry):
  same=a.Geometry.ParentIdefId==c.Geometry.ParentIdefId and all(a.Geometry.Xform[i,j]==c.Geometry.Xform[i,j] for i in range(4) for j in range(4))
 assert same and attrs(a.Attributes)==attrs(c.Attributes),k
assert {l.Id:l.DataCRC(0) for l in b.AllLayers}=={l.Id:l.DataCRC(0) for l in f.AllLayers}
wallmap=collections.defaultdict(list)
for k in wall_ids|{d['id'] for d in J['dorm']}:
 o=after[k];g=o.Geometry
 assert g.IsValid and g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True),k
 if k in wall_ids:wallmap[o.Attributes.GetUserString('AIFloor')].append((g,g.GetBoundingBox(True)))
oldW=collections.defaultdict(list)
for o in b.Objects:
 a=o.Attributes
 if a.GetUserString('BuildingZone')=='Teaching' and a.GetUserString('AIRole')=='window_plane':
  oldW[a.GetUserString('AIFloor')].append({'a':json.loads(a.GetUserString('BlockStart'))[:2],'b':json.loads(a.GetUserString('BlockEnd'))[:2]})
def inside(fl,p):
 return any(bb.Contains(p) and g.IsPointInside(p,.01,True) for g,bb in wallmap[fl])
issues=[]; counts=collections.Counter(); axes=collections.defaultdict(list)
for p in J['panels']:
 o=after[p['id']];g=o.Geometry
 assert isinstance(g,G.InstanceReferenceGeometry)
 a=o.Attributes
 q0=G.Point3d.Origin;q1=G.Point3d(float(a.GetUserString('BlockName').rsplit('_W',1)[1].split('_H')[0]),0,0)
 q0.Transform(g.Xform);q1.Transform(g.Xform)
 assert q0.DistanceTo(G.Point3d(*p['points'][0]))<.01 and q1.DistanceTo(G.Point3d(*p['points'][1]))<.01
 fl=p['floor'];role=p['role']
 axes[fl].append(dict(id=p['id'],role=role,points=[[q0.X,q0.Y],[q1.X,q1.Y]]))
 mid=(q0+q1)/2
 mid.Z=(p['top']+p['bottom'])/2
 if inside(fl,mid):issues.append(dict(id=p['id'],floor=fl,role=role,point=[mid.X,mid.Y,mid.Z]))
 else:counts[role]+=1
report=dict(archive=f.ArchiveVersion,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),unchanged=len(before.keys()&after.keys()),non_ai=sum(not b.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::') for o in before.values()),
 checked_panel_points=dict(counts),blocked=issues,teaching_wall_solids=len(J['walls']),retained_wall_solids=len(J['retained_walls']),new_panels=sum(not i.get('retained') for i in J['panels']),retained_panels=sum(bool(i.get('retained')) for i in J['panels']),panel_counts=J['counts'],dorm=collections.Counter(p['role'] for p in J['dorm']))
(W/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(W/'readback-axes.json').write_text(json.dumps(axes))
(W/'old-window-axes.json').write_text(json.dumps(oldW))
view=W/'wall-door-window-view-v9.3dm'
assert not view.exists() and f.Write(str(view),9)
print(json.dumps({**report,'blocked':len(issues)},ensure_ascii=False))
