import Rhino,json,os,hashlib
R='.//artifacts/south-stairs-20261118/'
p=R+'20261117-建模立面（无cad） (2).3dm'
f=Rhino.FileIO.File3dm.Read(p);layers=[{'id':str(l.Id),'index':l.Index,'path':l.FullPath,'visible':l.IsVisible,'locked':l.IsLocked} for l in f.Layers if not l.IsDeleted];protected={l['index'] for l in layers if l['path']=='本人建模' or l['path'].startswith('本人建模::')};objects=[]
for o in f.Objects:
 a=o.Attributes;objects.append({'id':str(a.ObjectId),'layer':a.LayerIndex,'crc':o.Geometry.DataCRC(0),'protected':a.LayerIndex in protected,'type':str(o.Geometry.ObjectType),'role':a.GetUserString('AIRole'),'floor':a.GetUserString('AIFloor')})
json.dump({'layers':layers,'objects':objects,'sha256':hashlib.sha256(open(p,'rb').read()).hexdigest()},open(R+'baseline.json','w'),ensure_ascii=False)
assert Rhino.RhinoDoc.Open(p)
result={'objects':len(objects),'protected_objects':sum(x['protected'] for x in objects),'protected_layers':[x for x in layers if x['index'] in protected],'documents':[{'serial':d.RuntimeSerialNumber,'name':d.Name} for d in Rhino.RhinoDoc.OpenDocuments()]}
