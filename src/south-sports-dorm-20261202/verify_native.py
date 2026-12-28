from pathlib import Path
import Rhino, json, math, collections, hashlib
G=Rhino.Geometry
R=Path('.//artifacts/south-sports-dorm-20261202')
src=json.loads((R/'source-model.json').read_text())
a=Rhino.FileIO.File3dm.Read(src['path'])
p=R/'combined-candidate.3dm'
b=Rhino.FileIO.File3dm.Read(str(p))
assert b and b.ArchiveVersion==80 and a.Settings.ModelUnitSystem==b.Settings.ModelUnitSystem
assert hashlib.sha256(Path(src['path']).read_bytes()).hexdigest()==src['sha256']
old={str(o.Attributes.ObjectId):o for o in a.Objects};new={str(o.Attributes.ObjectId):o for o in b.Objects}
d=json.loads((R/'dorm-report.json').read_text())
s=json.loads((R/'sports-report.json').read_text())
plan=json.loads((R/'dorm-build-plan.json').read_text())
removed=set(d['removed']+s['removed'])
added={row['id']:row for row in d['new']+s['new']}
fail=[]
checks=collections.Counter()
def check(cond,kind,val=None):
 checks[kind]+=1
 if not cond:fail.append(dict(kind=kind,value=val))
check(old.keys()-new.keys()==removed,'removal guids',list((old.keys()-new.keys())-removed))
check(new.keys()-old.keys()==set(added),'added guids',list((new.keys()-old.keys())-set(added)))
props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity','LayerIndex']
def attrs(att):
    u=att.GetUserStrings()
    return [getattr(att,p) for p in props],{k:u[k] for k in u.AllKeys},att.ObjectColor.ToArgb(),list(att.GetGroupList() or [])
def same(a,b):
 if a.DataCRC(0)==b.DataCRC(0):return True
 if not (isinstance(a,G.InstanceReferenceGeometry) and isinstance(b,G.InstanceReferenceGeometry)):return False
 return a.ParentIdefId==b.ParentIdefId and all(a.Xform[i,j]==b.Xform[i,j] for i in range(4) for j in range(4))
protected=collections.Counter()
for sid in old.keys() & new.keys():
 o,n=old[sid],new[sid]
 check(same(o.Geometry,n.Geometry) and attrs(o.Attributes)==attrs(n.Attributes),'unrelated geometry and attributes',[sid,a.Layers[o.Attributes.LayerIndex].FullPath])
 layer=a.Layers[o.Attributes.LayerIndex].FullPath
 if layer.startswith('本人建模') or layer.startswith('宿舍2'):protected[layer.split('::')[0]]+=1
nl={l.Id:l for l in b.Layers}
for l in a.Layers:check(l.Id in nl and l.DataCRC(0)==nl[l.Id].DataCRC(0),'existing layer',l.FullPath)
defs=lambda f:{str(d.Id):(d.Name,[str(i) for i in d.GetObjectIds()]) for d in f.AllInstanceDefinitions}
check(defs(a)==defs(b),'existing block definitions')
wallby=collections.defaultdict(list)
floorby=collections.defaultdict(list)
for sid,row in added.items():
 o=new[sid];g=o.Geometry
 role=row['role'];floor=row['floor']
 check(g.IsValid,'new geometry valid',row)
 if role not in ('sports_finish_region','sports_finish_remainder','balcony_rail'):
  check(g.IsSolid and not (g.DuplicateNakedEdgeCurves(True,True) or []),'new geometry closed',row)
 if role=='wall_solid':wallby[floor].append((g,g.GetBoundingBox(True)))
 if role.startswith('slab_'):floorby[floor].append((g,g.GetBoundingBox(True)))
def inside(wall,p):
 x,y,z=p
 q=G.Point3d(x,y,z)
 return any(bb.Min.X-.01<=x<=bb.Max.X+.01 and bb.Min.Y-.01<=y<=bb.Max.Y+.01 and bb.Min.Z-.01<=z<=bb.Max.Z+.01 and w.IsPointInside(q,.005,True) for w,bb in wall)
for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:
 wall=wallby[fl]
 for kind,items in [('door',plan['doors']),('window',plan['windows'])]:
  for k,row in enumerate(items):
   u,v=row['a'],row['b'];x=(u[0]+v[0])/2;y=(u[1]+v[1])/2
   tests=[(25,False),(1090,False),(2190,False),(2240,True)] if kind=='door' else [(1100,True),(1260,False),(2300,False),(2430,True)]
   for dz,wanted in tests:check(inside(wall,(x,y,z+dz))==wanted,'opening probe',[fl,kind,k,x,y,dz,wanted])
 for row in plan['furniture']:
  if row['kind']!='床':continue
  x0,y0,x1,y1=row['bbox'];check(not inside(wall,((x0+x1)/2,(y0+y1)/2,z+1500)),'room air',[fl,x0,y0])
 if fl!='3F':
  # Mid-span checks on opposite outside guard edges of the dormitory floor.
  for point in [(85000,103467.77292689),(91400,103467.77292689),(85900,86166.77292689),(92400,86166.77292689)]:
   x,y=point
   inward=-2 if y>100000 else 2
   for yy,wanted in [(y+inward,True),(y-inward,False)]:check(inside(floorby[fl],(x,yy,z-50))==wanted,'outer rail slab edge',[fl,x,yy,wanted])
  for x,y in [(81450,95100),(99000,100500),(83000,100500)]:
   check(not inside(floorby[fl],(x,y,z-50)),'floor shaft and stair void',[fl,x,y])
summary=dict(passed=not fail,archive_version=b.ArchiveVersion,added=len(added),removed=len(removed),unchanged=len(old.keys()&new.keys()),unchanged_protected=dict(protected),checks=dict(checks),failures=fail,final_path=str(p))
(R/'qa-combined.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
result={**summary,'failures':fail[:24],'failure_count':len(fail)}
