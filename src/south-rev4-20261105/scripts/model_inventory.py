import Rhino,json
r='.//artifacts/south-rev4-20261105/'
s=Rhino.DocObjects.ObjectEnumeratorSettings();s.HiddenObjects=True;s.LockedObjects=True;s.NormalObjects=True
rows=[]
for o in doc.Objects.GetObjectList(s):
 if not doc.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::'):continue
 b=o.Geometry.GetBoundingBox(True);u=o.Attributes.GetUserStrings();rows.append({'id':str(o.Id),'layer':doc.Layers[o.Attributes.LayerIndex].FullPath,'type':o.Geometry.GetType().Name,'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]],'crc':o.Geometry.DataCRC(0),'user':{k:u[k] for k in u.AllKeys}})
json.dump(rows,open(r+'baseline.json','w'),ensure_ascii=False)
result={'objects':len(rows),'columns':[x for x in rows if 'column' in str(x['user'])][:2],'door':[x for x in rows if 'door' in str(x['user'])][:2]}
