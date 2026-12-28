import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-repair-20261105/';run='south-repair-20261105';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
objs=list(doc.Objects.GetObjectList(settings));new=[o for o in objs if o.Attributes.GetUserString('AIRun') in ['south-multifloor-20261105',run]];ids=[str(o.Id) for o in new];json.dump(ids,open(r+'generated-ids.json','w'));hide=[str(o.Id) for o in objs if not o.Attributes.GetUserString('AIRun') and o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject and not o.IsHidden]
for sid in hide:doc.Objects.Hide(System.Guid(sid),True)
json.dump(hide,open(r+'capture-hidden.json','w'));result={'new_objects':len(ids),'source_hidden':len(hide),'views':[v.ActiveViewport.Name for v in doc.Views]}
