import Rhino,json,System
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-fourth-correction-20261117/'
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True;settings.ReferenceObjects=True
assert doc.Name=='多层第四版-工作副本.3dm'
rows=[]
for o in doc.Objects.GetObjectList(settings):
 if o.IsInstanceDefinitionGeometry:continue
 g=o.Geometry;b=g.GetBoundingBox(True);a=o.Attributes
 rows.append({'id':str(o.Id),'type':str(o.ObjectType),'layer':doc.Layers[a.LayerIndex].FullPath,'crc':g.DataCRC(0),'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]],'role':a.GetUserString('AIRole'),'floor':a.GetUserString('AIFloor'),'zone':a.GetUserString('BuildingZone'),'run':a.GetUserString('AIRun'),'hidden':o.IsHidden})
json.dump(rows,open(root+'baseline-objects.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump([{'id':str(l.Id),'path':l.FullPath,'crc':l.DataCRC(0)} for l in doc.Layers if not l.IsDeleted],open(root+'baseline-layers.json','w',encoding='utf-8'),ensure_ascii=False)
assert not any(x['role'] in ['facade_reference_adapted','facade_slab_edge'] for x in rows)
result={'objects':len(rows),'roles':dict(Counter(x['role'] for x in rows))}
