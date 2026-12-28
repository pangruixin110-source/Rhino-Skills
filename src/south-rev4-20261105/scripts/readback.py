import Rhino,System,json
from collections import Counter
r='.//artifacts/south-rev4-20261105/';path=json.load(open(r+'saved.json'))['path'];f=Rhino.FileIO.File3dm.Read(path);old=Rhino.FileIO.File3dm.Read('.//南方某小学/20261105-多层建模-第3次修改.3dm');m=json.load(open(r+'merge-report.json'));removed=set(m['removed_ids']);bad=[];preserved=0
for o in old.Objects:
 if str(o.Attributes.ObjectId) in removed:continue
 n=f.Objects.FindId(o.Attributes.ObjectId)
 if not n or n.Geometry.DataCRC(0)!=o.Geometry.DataCRC(0) or n.Attributes.LayerIndex!=o.Attributes.LayerIndex:bad.append(str(o.Attributes.ObjectId))
 else:preserved+=1
layersbad=[]
for l in old.Layers:
 n=f.Layers.FindId(l.Id)
 if not n or n.Name!=l.Name or n.ParentLayerId!=l.ParentLayerId or n.Color.ToArgb()!=l.Color.ToArgb() or n.IsLocked!=l.IsLocked or n.IsVisible!=l.IsVisible:layersbad.append(str(l.Id))
model=[o for o in f.Objects if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject and f.Layers.FindIndex(o.Attributes.LayerIndex).FullPath.startswith('AI建模::')];invalid=[str(o.Attributes.ObjectId) for o in model if not o.Geometry.IsValid];text=next(l for l in f.Layers if l.FullPath.lower()=='ref::text')
report={'path':path,'units':str(f.Settings.ModelUnitSystem),'model_objects':len(model),'unchanged_source_and_model_objects':preserved,'unintended_object_changes':bad,'unintended_layer_changes':layersbad,'invalid':invalid,'text_visible':text.IsVisible,'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in model))};json.dump(report,open(r+'readback.json','w'),ensure_ascii=False,indent=2);result=report
if bad or layersbad or invalid or len(model)!=2112 or text.IsVisible:raise Exception('Readback failed')
