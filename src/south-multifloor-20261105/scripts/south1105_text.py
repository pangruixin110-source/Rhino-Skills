import Rhino,System,json
G=Rhino.Geometry;refs=[l for l in doc.Layers if not l.IsDeleted and l.Name.lower()=='ref' and l.ParentLayerId==System.Guid.Empty]
if len(refs)!=1:raise Exception('Ambiguous REF root')
ref=refs[0];ls=[l for l in doc.Layers if not l.IsDeleted and l.Name.lower()=='text' and l.ParentLayerId==ref.Id]
if ls:tl=ls[0]
else:
 l=Rhino.DocObjects.Layer();l.Name='text';l.ParentLayerId=ref.Id;idx=doc.Layers.Add(l)
 if idx<0:raise Exception('Cannot create REF text child')
 tl=doc.Layers[idx]
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True;n=0;oldlayers=set()
for o in list(doc.Objects.GetObjectList(settings)):
 if isinstance(o.Geometry,(G.TextEntity,G.TextDot)):
  a=o.Attributes.Duplicate();oldlayers.add(a.LayerIndex)
  if not a.GetUserString('AIOriginalTextLayer'):a.SetUserString('AIOriginalTextLayer',doc.Layers[a.LayerIndex].FullPath)
  a.LayerIndex=tl.Index;doc.Objects.ModifyAttributes(o.Id,a,True);n+=1
l=doc.Layers[tl.Index];l.IsVisible=False;l.SetPersistentVisibility(False);doc.Layers.Modify(l,l.Index,True)
for idx in oldlayers:
 old=doc.Layers[idx]
 if old.Index!=tl.Index and old.Name=='text' and old.FullPath.endswith('::text') and not any(o.Attributes.LayerIndex==idx for o in doc.Objects.GetObjectList(settings)):doc.Layers.Delete(idx,True)
result={'text_count':n,'text_layer':'REF::text','visible':doc.Layers[tl.Index].IsVisible,'reused_existing_ref':True}
