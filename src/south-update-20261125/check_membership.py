import Rhino,json,collections
W='.//artifacts/south-update-20261125/';rows=[]
for name in ['base.3dm','cad-native.3dm']:
 f=Rhino.FileIO.File3dm.Read(W+name);members={oid for df in f.AllInstanceDefinitions for oid in df.GetObjectIds()};wrong=[o for o in f.Objects if o.Attributes.ObjectId in members and o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject];rows.append({'name':name,'file_objects':len(list(f.Objects)),'definition_members':len(members),'wrong_mode_members':len(wrong),'true_scene':sum(o.Attributes.ObjectId not in members for o in f.Objects)})
result=rows
