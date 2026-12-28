import Rhino,json,System
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-update-20261117/'
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True;settings.ReferenceObjects=True
rows=[]
for o in doc.Objects.GetObjectList(settings):
 if o.IsInstanceDefinitionGeometry:continue
 g=o.Geometry;b=g.GetBoundingBox(True);a=o.Attributes
 rows.append({'id':str(o.Id),'type':str(o.ObjectType),'layer':doc.Layers[a.LayerIndex].FullPath,'crc':g.DataCRC(0),'attrs_json':a.ToJSON(Rhino.FileIO.SerializationOptions()),'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]],'role':a.GetUserString('AIRole'),'floor':a.GetUserString('AIFloor'),'zone':a.GetUserString('BuildingZone'),'run':a.GetUserString('AIRun'),'hidden':o.IsHidden})
json.dump(rows,open(root+'baseline-objects.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump([{'id':str(l.Id),'path':l.FullPath,'crc':l.DataCRC(0)} for l in doc.Layers if not l.IsDeleted],open(root+'baseline-layers.json','w',encoding='utf-8'),ensure_ascii=False)
new=Rhino.RhinoDoc.Create(None);new.ModelUnitSystem=Rhino.UnitSystem.Millimeters;new.ModelAbsoluteTolerance=.01
path=root+'原始邮件附件/20261116-南方某小学-平面图_t3_t3(新楼板).dwg'
ok=Rhino.RhinoApp.RunScript(new.RuntimeSerialNumber,'_-Import "'+path+'" _Enter',False)
json.dump({'baseline_serial':doc.RuntimeSerialNumber,'cad_serial':new.RuntimeSerialNumber},open(root+'documents.json','w'))
result={'baseline_objects':len(rows),'roles':dict(Counter(x['role'] for x in rows)),'cad_serial':new.RuntimeSerialNumber,'cad_imported':ok,'cad_objects':new.Objects.Count}
