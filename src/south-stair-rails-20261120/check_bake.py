import Rhino,json,System
S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True
rows=[]
for o in doc.Objects.GetObjectList(S):
 rows.append({'id':str(o.Id),'name':o.Attributes.Name,'type':o.Geometry.GetType().FullName,'layer':doc.Layers[o.Attributes.LayerIndex].FullPath,'isdef':o.IsInstanceDefinitionGeometry,'vertices':o.Geometry.Vertices.Count if hasattr(o.Geometry,'Vertices')else None})
result={'objects':rows,'definitions':[{'id':str(d.Id),'name':d.Name,'objects':[str(o.Id)for o in d.GetObjects()]}for d in doc.InstanceDefinitions if not d.IsDeleted]};json.dump(result,open('.//artifacts/south-stair-rails-20261120/bake-state.json','w'),ensure_ascii=False,indent=2)
