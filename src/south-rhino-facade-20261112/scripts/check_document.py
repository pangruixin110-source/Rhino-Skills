import Rhino,System,json
from collections import Counter
r='.//artifacts/south-rhino-facade-20261112/';old=json.load(open(r+'baseline.json',encoding='utf-8'));missing=[];changed=[];attr=[]
for x in old:
 o=doc.Objects.FindId(System.Guid(x['id']))
 if o is None:missing.append(x['id']);continue
 if o.Geometry.DataCRC(0)!=x['crc']:changed.append(x['id'])
 a=o.Attributes
 if doc.Layers[a.LayerIndex].FullPath!=x['layer'] or a.Name!=x['name'] or str(a.ObjectColor)!=x['color'] or str(a.Mode)!=x['mode']:attr.append(x['id'])
layerdiff=[]
for x in json.load(open(r+'baseline-layers.json',encoding='utf-8')):
 l=doc.Layers.FindId(System.Guid(x['id']))
 if l is None or l.FullPath!=x['path'] or str(l.Color)!=x['color'] or l.IsVisible!=x['visible'] or l.IsLocked!=x['locked']:layerdiff.append(x['path'])
ids=json.load(open(r+'facade-created-ids.json'));invalid=[];bounds=Rhino.Geometry.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));assert o and o.Geometry.IsValid;bounds.Union(o.Geometry.GetBoundingBox(True))
text=next(l for l in doc.Layers if l.FullPath.lower()=='ref::text');result={'preserved_original_objects':len(old),'missing':missing,'changed_geometry':changed,'changed_attributes':attr,'changed_original_layers':layerdiff,'new_instances':len(ids),'units':str(doc.ModelUnitSystem),'tolerance':doc.ModelAbsoluteTolerance,'text_layer_visible':text.IsVisible,'facade_bounds':[[bounds.Min.X,bounds.Min.Y,bounds.Min.Z],[bounds.Max.X,bounds.Max.Y,bounds.Max.Z]]};json.dump(result,open(r+'document-check.json','w',encoding='utf-8'),ensure_ascii=False,indent=2);assert not missing and not changed and not attr and not layerdiff and not text.IsVisible
