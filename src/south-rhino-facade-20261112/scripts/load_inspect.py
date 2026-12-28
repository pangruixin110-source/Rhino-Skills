import Rhino,System,json
from collections import Counter
p='.//南方某小学/20261105-多层建模-第4次修改.3dm';ok=doc.ReadFile(p,Rhino.FileIO.FileReadOptions());assert ok
r='.//artifacts/south-rhino-facade-20261112/';rows=[]
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True;settings.ReferenceObjects=True
for o in doc.Objects.GetObjectList(settings):
 if o.IsInstanceDefinitionGeometry:continue
 g=o.Geometry;b=g.GetBoundingBox(True);a=o.Attributes
 rows.append({'id':str(o.Id),'type':str(o.ObjectType),'layer':doc.Layers[a.LayerIndex].FullPath,'crc':g.DataCRC(0),'attrs_crc':a.DataCRC(0),'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]],'role':a.GetUserString('AIRole'),'floor':a.GetUserString('AIFloor'),'zone':a.GetUserString('BuildingZone'),'run':a.GetUserString('AIRun'),'hidden':o.IsHidden})
json.dump(rows,open(r+'baseline.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump([{'id':str(l.Id),'path':l.FullPath,'crc':l.DataCRC(0)} for l in doc.Layers],open(r+'baseline-layers.json','w',encoding='utf-8'),ensure_ascii=False)
result={'loaded':ok,'objects':len(rows),'roles':dict(Counter(x['role'] for x in rows)),'floors':dict(Counter(x['floor'] for x in rows)),'units':str(doc.ModelUnitSystem)}
