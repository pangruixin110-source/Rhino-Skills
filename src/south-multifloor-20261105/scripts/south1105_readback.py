import Rhino,System,json
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-multifloor-20261105/';path=root+'20261105-多层建模-第1次修改.3dm';f=Rhino.FileIO.File3dm.Read(path)
new=[o for o in f.Objects if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject and o.Attributes.GetUserString('AIRun')=='south-multifloor-20261105'];bad=[];mismatch=[];openids=[];box=G.BoundingBox.Empty
for o in new:
 g=o.Geometry;role=o.Attributes.GetUserString('AIRole');oid=o.Attributes.ObjectId;actual=doc.Objects.FindId(oid)
 if not g.IsValid:bad.append(str(oid))
 if actual is None or g.DataCRC(0)!=actual.Geometry.DataCRC(0) or actual.Attributes.LayerIndex!=o.Attributes.LayerIndex:mismatch.append(str(oid))
 if role in ['wall_solid','column_solid','slab_finish_200','slab_structure_100'] and (not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or [])):openids.append(str(oid))
 box.Union(actual.Geometry.GetBoundingBox(True))
tl=next(l for l in f.Layers if l.FullPath.lower()=='ref::text');texts=[o for o in f.Objects if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject and isinstance(o.Geometry,(G.TextEntity,G.TextDot))]
report={'path':path,'objects':len(new),'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in new)),'invalid':bad,'nonclosed':openids,'geometry_or_layer_mismatch':mismatch,'text_count':len(texts),'texts_in_ref':all(o.Attributes.LayerIndex==tl.Index for o in texts),'text_visible':tl.IsVisible,'units':str(f.Settings.ModelUnitSystem),'bbox':[[box.Min.X,box.Min.Y,box.Min.Z],[box.Max.X,box.Max.Y,box.Max.Z]]}
json.dump(report,open(root+'saved-verification.json','w',encoding='utf-8'),indent=2)
if len(new)!=1727 or bad or openids or mismatch or tl.IsVisible or not report['texts_in_ref']:raise Exception('Saved verification failed')
result=report
