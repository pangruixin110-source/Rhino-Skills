import Rhino,System,json
r='.//artifacts/south-newcad-20261105/';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True;objs=list(doc.Objects.GetObjectList(settings));ids=[str(o.Id) for o in objs if o.Attributes.GetUserString('AIRun')];hide=[str(o.Id) for o in objs if not o.Attributes.GetUserString('AIRun') and not o.IsHidden]
for sid in hide:doc.Objects.Hide(System.Guid(sid),True)
json.dump(ids,open(r+'generated-ids.json','w'));json.dump(hide,open(r+'capture-hidden.json','w'));result={'model_objects':len(ids),'source_hidden':len(hide)}
