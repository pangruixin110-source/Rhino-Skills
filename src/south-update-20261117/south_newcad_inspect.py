import Rhino,json
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-update-20261117/'
opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=8;doc.WriteFile(root+'imported-original.3dm',opts)
layers=[{'index':l.Index,'name':l.FullPath,'count':sum(o.Attributes.LayerIndex==l.Index for o in doc.Objects)} for l in doc.Layers if not l.IsDeleted]
frames=[];texts=[]
for o in doc.Objects:
 g=o.Geometry
 if isinstance(g,G.TextEntity):texts.append({'text':g.PlainText,'p':[g.Plane.OriginX,g.Plane.OriginY]})
 if '图框' in doc.Layers[o.Attributes.LayerIndex].Name:
  b=g.GetBoundingBox(True);frames.append({'id':str(o.Id),'type':g.GetType().Name,'bbox':[[b.Min.X,b.Min.Y],[b.Max.X,b.Max.Y]],'closed':g.IsClosed if isinstance(g,G.Curve) else None})
json.dump({'layers':layers,'frames':frames,'texts':texts},open(root+'import-inspect.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
result={'objects':doc.Objects.Count,'layers':len(layers),'saved_original':True}
