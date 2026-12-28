import Rhino,System,json,hashlib,collections,math
from pathlib import Path
G=Rhino.Geometry
w=Path('.//artifacts/south-mcp-production-20261209')
base_path=Path.home()/'Desktop/rhino建模文件/南方某小学/20261209-南方某小学-墙门窗及运动场楼板审阅-Rhino8.3dm'
path=w/'production-final-v8.3dm'
t=json.loads((w/'merge-report.json').read_text())
e=json.loads((w/'extra-final-report.json').read_text())
f0=Rhino.FileIO.File3dm.Read(str(base_path))
f=Rhino.FileIO.File3dm.Read(str(path))
assert f.ArchiveVersion==80
before={str(o.Attributes.ObjectId):o for o in f0.Objects}
after={str(o.Attributes.ObjectId):o for o in f.Objects}
removed=set(t['removed_ids'])|set(e['removed'])
expected=set(t['walls'])|{p['id'] for p in t['panels']}|{t['slab']['id']}|{p['id'] for p in e['new']}
assert before.keys()-after.keys()==removed
assert expected<=after.keys()-before.keys()
assert all(f0.Layers[before[k].Attributes.LayerIndex].FullPath.startswith('AI建模::') for k in removed)
assert all(f.Layers[after[k].Attributes.LayerIndex].FullPath.startswith('AI建模::') for k in expected)
olddefs={v.Id:(v.Name,list(v.GetObjectIds())) for v in f0.AllInstanceDefinitions}
defs={v.Id:(v.Name,list(v.GetObjectIds())) for v in f.AllInstanceDefinitions}
assert all(defs[k]==old for k,old in olddefs.items())
assert after.keys()-before.keys()-expected=={str(i) for k,(_,ids) in defs.items() if k not in olddefs for i in ids}
def at(a):
 u=a.GetUserStrings()
 return a.Name,a.LayerIndex,a.Mode,a.MaterialIndex,a.LinetypeIndex,a.ObjectColor.ToArgb(),a.ColorSource,a.MaterialSource,a.WireDensity,list(a.GetGroupList() or []),{i:u[i] for i in u.AllKeys}
for k in before.keys() & after.keys():
 a,b=before[k],after[k]
 same=a.Geometry.DataCRC(0)==b.Geometry.DataCRC(0)
 if not same and isinstance(a.Geometry,G.InstanceReferenceGeometry) and isinstance(b.Geometry,G.InstanceReferenceGeometry):
  same=a.Geometry.ParentIdefId==b.Geometry.ParentIdefId and all(a.Geometry.Xform[i,j]==b.Geometry.Xform[i,j] for i in range(4) for j in range(4))
 assert same and at(a.Attributes)==at(b.Attributes),k
assert {l.Id:l.DataCRC(0) for l in f0.AllLayers}=={l.Id:l.DataCRC(0) for l in f.AllLayers}
for key in expected:
 g=after[key].Geometry
 assert g.IsValid,key
wallmap=collections.defaultdict(list)
for key in t['walls']:
 o=after[key];g=o.Geometry
 assert g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True)
 wallmap[o.Attributes.GetUserString('AIFloor')].append((g,g.GetBoundingBox(True)))
raw=json.loads((w.parent/'south-cad-20261208/wall-candidate/new-plan.json').read_text())
plan=json.loads((w/'solid-plan.json').read_text())
checks=0;issues=[]
for fl,r in raw.items():
 for i,(axis,dep) in enumerate(zip(r['doors'],r['door_depths'])):
  if len(dep['jambs'])!=2:
   issues.append([fl,i,'single jamb']);continue
  aa,bb=axis;dx,dy=bb[0]-aa[0],bb[1]-aa[1];length=math.hypot(dx,dy);nx,ny=-dy/length,dx/length
  _,_,p0,p1=dep['jambs'][0];_,_,q0,q1=dep['jambs'][1]
  ok=True
  for v in (.2,.5,.8):
   lo=(1-v)*p0+v*q0;hi=(1-v)*p1+v*q1
   for u in (.05,.5,.95):
    n=lo+(hi-lo)*u;x=aa[0]+dx*v+nx*n;y=aa[1]+dy*v+ny*n
    for z,expected_value in [(2100,False),(2300,True)]:
     pt=G.Point3d(x,y,plan[fl]['z']+z)
     present=any(bb.Contains(pt) and g.IsPointInside(pt,.02,True) for g,bb in wallmap[fl])
     ok=ok and present==expected_value
  if ok:checks+=1
  else:issues.append([fl,i,'section failed'])
slabs={}
for key in expected:
 o=after[key]; a=o.Attributes
 if a.Name not in ('GF-运动场承托楼板-150','2F-运动场承托楼板-150','RF-教学区楼板150'):continue
 g=o.Geometry;bb=g.GetBoundingBox(True)
 assert g.IsSolid and abs(bb.Max.Z-bb.Min.Z-150)<.01
 cap=[p for p in g.Faces if abs(p.GetBoundingBox(True).Min.Z-bb.Max.Z)<.01 and abs(p.GetBoundingBox(True).Max.Z-bb.Max.Z)<.01]
 slabs[a.Name]=dict(z=bb.Max.Z,thickness=bb.Max.Z-bb.Min.Z,holes=sum(max(0,p.Loops.Count-1) for p in cap))
qa=dict(archive=f.ArchiveVersion,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),unchanged=len(before.keys()&after.keys()),non_ai_unchanged=sum(not f0.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::') for o in before.values()),added=len(expected),removed=len(removed),counts=collections.Counter(r['category'] for r in e['new']),teaching_walls=len(t['walls']),panels=t['counts'],door_head_checks=checks,door_head_issues=issues,slabs=slabs,build_failures=e['failed'])
(w/'production-qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
# Separate v9 work copy preserves the delivery archive while enabling view commands.
vp=w/'capture-view-v9.3dm'
assert not vp.exists() and f.Write(str(vp),9)
print(json.dumps(qa,ensure_ascii=False))
