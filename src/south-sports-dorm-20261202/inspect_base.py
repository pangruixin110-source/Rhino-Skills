import Rhino,json
from pathlib import Path
G=Rhino.Geometry
r=Path('.//artifacts/south-sports-dorm-20261202')
path=json.loads((r/'source-model.json').read_text())['path']
f=Rhino.FileIO.File3dm.Read(path)
defs={d.Id:d for d in f.AllInstanceDefinitions}; objects={o.Attributes.ObjectId:o for o in f.Objects}
def box(g,xf):
 if isinstance(g,G.InstanceReferenceGeometry):
  bb=G.BoundingBox.Empty
  for i in defs[g.ParentIdefId].GetObjectIds():bb.Union(box(objects[i].Geometry,xf*g.Xform))
  return bb
 h=g.Duplicate();h.Transform(xf);return h.GetBoundingBox(True)
rows=[]
for o in f.Objects:
 a=o.Attributes
 if a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:continue
 g=o.Geometry
 bb=box(g,G.Transform.Identity)
 s=a.GetUserStrings()
 rows.append(dict(id=str(a.ObjectId),layer=f.Layers[a.LayerIndex].FullPath,name=a.Name,typ=g.GetType().Name,bb=[list(bb.Min),list(bb.Max)],users={k:s[k] for k in s.AllKeys},valid=bb.IsValid))
(r/'base-index.json').write_text(json.dumps(rows,ensure_ascii=False))
result=dict(objects=len(rows),archive=f.ArchiveVersion,units=str(f.Settings.ModelUnitSystem),tol=f.Settings.ModelAbsoluteTolerance,layer_count=f.Layers.Count)
