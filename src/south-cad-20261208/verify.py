import Rhino,json,hashlib
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-cad-20261208')
p=json.loads((W.parent/'south-perimeter-20261203/rev2/publication.json').read_text())
base=Rhino.FileIO.File3dm.Read(p['path'])
path=W/'slab-review-v8.3dm'
f=Rhino.FileIO.File3dm.Read(str(path))
assert f.ArchiveVersion==80
before={str(x.Attributes.ObjectId):x for x in base.Objects}
after={str(x.Attributes.ObjectId):x for x in f.Objects}
built=json.loads((W/'slab-build.json').read_text())
plan={p['floor']:p for p in json.loads((W/'slab-plan.json').read_text())}
assert before.keys()-after.keys()=={r['old'] for r in built}
assert after.keys()-before.keys()=={k for r in built for k in r['new']}
assert all(base.Layers[before[r['old']].Attributes.LayerIndex].FullPath=='AI建模::0-楼板线' for r in built)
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
assert {x.Id:(x.Name,list(x.GetObjectIds())) for x in base.AllInstanceDefinitions}=={x.Id:(x.Name,list(x.GetObjectIds())) for x in f.AllInstanceDefinitions}
overlays={}
for row in built:
 fl=row['floor'];p=plan[fl];source=[]
 for o in [p['source_outer']]+p['source_holes']:
  source.append(dict(id=o['id'],role='slab',points=o['xy']))
 model=[];vol=0
 for key in row['new']:
  g=after[key].Geometry
  b=g.GetBoundingBox(True);z=p['z']
  assert g.IsSolid and g.IsValid and not g.DuplicateNakedEdgeCurves(True,True)
  assert max(abs(b.Min.Z-z+150),abs(b.Max.Z-z))<.01
  vol+=abs(G.VolumeMassProperties.Compute(g).Volume)
  for face in g.Faces:
   bb=face.GetBoundingBox(True)
   if abs(bb.Min.Z-z)>.001 or abs(bb.Max.Z-z)>.001:continue
   for idx,l in enumerate(face.Loops):
    c=l.To3dCurve();ok,ps=c.TryGetPolyline()
    if not ok:ok,ps=c.ToPolyline(.25,.02,0,0).TryGetPolyline()
    assert ok
    model.append(dict(id=key+':'+str(idx),role='slab',points=[[pt.X,pt.Y] for pt in ps]))
 assert model and abs(vol-p['new_area']*150)<max(500,vol*1e-7)
 overlays[fl]=dict(tolerance_mm=1,source=source,model=model)
(W/'overlay-inputs.json').write_text(json.dumps(overlays))
result=dict(archive_version=80,unchanged=len(before.keys()&after.keys()),changed_layers=['AI建模::0-楼板线'],floors=list(overlays),baseline_sha=json.loads((W.parent/'south-perimeter-20261203/rev2/publication.json').read_text())['sha256'],sha256=hashlib.sha256(path.read_bytes()).hexdigest(),review_only=True)
(W/'slab-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
review=W/'slab-view-v9.3dm'
assert not review.exists() and f.Write(str(review),9)
