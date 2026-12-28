import Rhino,System,json
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';path=r+'20261105-多层建模-第3次修改.3dm';f=Rhino.FileIO.File3dm.Read(path);lookup={str(o.Attributes.ObjectId):o for o in f.Objects};merge=json.load(open(r+'merge-report.json'));skip=set(merge['removed_ids']+merge.get('modified_display_ids',[]));missing=[];changed=[]
for row in json.load(open(r+'merge-baseline.json')):
 if row['id'] in skip:continue
 o=lookup.get(row['id'])
 if o is None:missing.append(row['id'])
 elif o.Geometry.DataCRC(0)!=row['crc'] or o.Attributes.LayerIndex!=row['layer']:changed.append(row['id'])
model=[o for o in f.Objects if o.Attributes.GetUserString('AIRun')];bad=[];unclosed=[];mismatch=[];solids=0
for o in model:
 g=o.Geometry;actual=doc.Objects.FindId(o.Attributes.ObjectId)
 if not g.IsValid:bad.append(str(o.Attributes.ObjectId))
 if actual is None or actual.Geometry.DataCRC(0)!=g.DataCRC(0) or actual.Attributes.LayerIndex!=o.Attributes.LayerIndex:mismatch.append(str(o.Attributes.ObjectId))
 if o.Attributes.GetUserString('AIRole') in ['wall_solid','column_solid','slab_finish_200','slab_structure_100']:
  solids+=1
  if not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or []):unclosed.append(str(o.Attributes.ObjectId))
old=Rhino.FileIO.File3dm.Read('.//南方某小学/20261105-多层建模-第2次修改.3dm');layerchanges=[]
for l in old.Layers:
 n=f.Layers.FindIndex(l.Index)
 if n is None or (l.Name,l.ParentLayerId,l.Color,l.PlotColor,l.PlotWeight,l.LinetypeIndex,l.IsVisible,l.IsLocked)!=(n.Name,n.ParentLayerId,n.Color,n.PlotColor,n.PlotWeight,n.LinetypeIndex,n.IsVisible,n.IsLocked):layerchanges.append(l.FullPath)
tl=next(l for l in f.Layers if l.FullPath.lower()=='ref::text');report={'path':path,'units':str(f.Settings.ModelUnitSystem),'model_objects':len(model),'solids':solids,'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in model)),'removed_superseded':len(merge['removed_ids']),'modified_display_surfaces':len(merge.get('modified_display_ids',[])),'original_missing_unexpected':missing,'original_changed_unexpected':changed,'original_layer_properties_changed':layerchanges,'invalid':bad,'unclosed':unclosed,'saved_mismatch':mismatch,'text_visible':tl.IsVisible};json.dump(report,open(r+'saved-verification.json','w'),ensure_ascii=False,indent=2)
if missing or changed or layerchanges or bad or unclosed or mismatch or tl.IsVisible or len(model)!=2026:raise Exception('Final saved model verification failed')
result=report
