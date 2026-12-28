import Rhino,System,json,hashlib,math,collections
from pathlib import Path
G=Rhino.Geometry
A=Path('.//artifacts/south-cad-20261208');W=Path('.//artifacts/south-mcp-production-20261209')
m=json.loads((W/'merge-report.json').read_text())
plan=json.loads((W/'solid-plan.json').read_text())
raw=json.loads((A/'wall-candidate/new-plan.json').read_text())
base=Rhino.FileIO.File3dm.Read(str(A.parent/'south-sports-20261209/sports-readback.3dm'))
f=Rhino.FileIO.File3dm.Read(m['path'])
assert f.ArchiveVersion==80
before={str(o.Attributes.ObjectId):o for o in base.Objects}
after={str(o.Attributes.ObjectId):o for o in f.Objects}
assert before.keys()-after.keys()==set(m['removed_ids'])
new_ids=m['walls']+[r['id'] for r in m['panels']]+[m['slab']['id']]
expected=set(new_ids)
assert expected<=after.keys()
old_defs={v.Id:(v.Name,list(v.GetObjectIds())) for v in base.AllInstanceDefinitions}
new_defs={v.Id:(v.Name,list(v.GetObjectIds())) for v in f.AllInstanceDefinitions}
assert all(new_defs[k]==v for k,v in old_defs.items())
definition_extra={str(oid) for k,(_,ids) in new_defs.items() if k not in old_defs for oid in ids}
assert after.keys()-before.keys()==expected|definition_extra
def attrs(a):
 u=a.GetUserStrings()
 return (a.Name,a.LayerIndex,a.Mode,a.MaterialIndex,a.LinetypeIndex,a.ObjectColor.ToArgb(),a.ColorSource,
         a.MaterialSource,a.WireDensity,list(a.GetGroupList() or []),{k:u[k] for k in u.AllKeys})
for key in before.keys()&after.keys():
 a,b=before[key],after[key]
 same=a.Geometry.DataCRC(0)==b.Geometry.DataCRC(0)
 if not same and isinstance(a.Geometry,G.InstanceReferenceGeometry) and isinstance(b.Geometry,G.InstanceReferenceGeometry):
  same=a.Geometry.ParentIdefId==b.Geometry.ParentIdefId and all(a.Geometry.Xform[i,j]==b.Geometry.Xform[i,j] for i in range(4) for j in range(4))
 assert same and attrs(a.Attributes)==attrs(b.Attributes),key
assert {l.Id:l.DataCRC(0) for l in base.AllLayers}=={l.Id:l.DataCRC(0) for l in f.AllLayers}
walls=collections.defaultdict(list)
for key in m['walls']:
 o=after[key]; g=o.Geometry
 assert g.IsValid and g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True),key
 walls[o.Attributes.GetUserString('AIFloor')].append((g,g.GetBoundingBox(True)))
def occupied(fl,x,y,z):
 p=G.Point3d(x,y,z)
 return any(bb.Contains(p) and g.IsPointInside(p,.02,True) for g,bb in walls[fl])
issues=[]; checked=0
for fl,r in raw.items():
 basez=plan[fl]['z']
 for i,(axis,dep) in enumerate(zip(r['doors'],r['door_depths'])):
  aa,bb=axis
  if len(dep['jambs'])!=2:
   issues.append(dict(floor=fl,index=i,axis=axis,reason='single jamb'));continue
  _,_,p0,p1=dep['jambs'][0];_,_,q0,q1=dep['jambs'][1]
  dx,dy=bb[0]-aa[0],bb[1]-aa[1];ll=math.hypot(dx,dy);nx,ny=-dy/ll,dx/ll
  misses=[]
  for t in [.2,.5,.8]:
   lo=(1-t)*p0+t*q0; hi=(1-t)*p1+t*q1
   for u in [.05,.50,.95]:
    d=lo+(hi-lo)*u;x=aa[0]+dx*t+nx*d;y=aa[1]+dy*t+ny*d
    below=occupied(fl,x,y,basez+2100)
    above=occupied(fl,x,y,basez+2300)
    if below or not above:misses.append([round(x,3),round(y,3),below,above])
  checked+=1
  if misses:issues.append(dict(floor=fl,index=i,axis=axis,failed_samples=misses))
g=after[m['slab']['id']].Geometry
assert g.IsValid and g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True)
top=[face for face in g.Faces if all(abs(z-5400)<.001 for z in [face.GetBoundingBox(True).Min.Z,face.GetBoundingBox(True).Max.Z])]
assert len(top)==1 and top[0].Loops.Count==1
c=top[0].Loops[0].To3dCurve()
cad=Rhino.FileIO.File3dm.Read(str(A/'cad-native.3dm'))
data=json.loads((A/'vectors.json').read_text())['slab-2F'][3]
src=cad.Objects.FindId(System.Guid(data['id'])).Geometry.DuplicateCurve()
for parent in reversed(data['path']):assert src.Transform(cad.Objects.FindId(System.Guid(parent)).Geometry.Xform)
origin=next(q['origin'] for q in json.loads((A/'frames.json').read_text()) if q['role']=='slab' and q['floor']=='2F')
assert src.Transform(G.Transform.Translation(-origin[0],-origin[1],5400-src.PointAtStart.Z))
def xy(curve):
 ok,ps=curve.ToPolyline(.05,.01,0,0).TryGetPolyline();assert ok
 return [[p.X,p.Y] for p in ps]
(W/'slab-overlay-input.json').write_text(json.dumps(dict(tolerance_mm=1,source=[dict(id=data['id'],role='slab',points=xy(src))],model=[dict(id=m['slab']['id'],role='slab',points=xy(c))])))
path=Path(m['path'])
result=dict(archive_version=f.ArchiveVersion,unchanged_objects=len(before.keys()&after.keys()),new_visible=len(new_ids),doors_sampled=checked,door_exceptions=issues,slab=m['slab'],sha256=hashlib.sha256(path.read_bytes()).hexdigest())
(W/'model-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
