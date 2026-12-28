import Rhino,rhinoscriptsyntax as rs,json,re
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-multifloor-20261105/'
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
json.dump([{'index':l.Index,'id':str(l.Id),'raw':l.Name,'name':dec(l.Name),'color':l.Color.ToArgb()} for l in doc.Layers if not l.IsDeleted],open(root+'layers.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
blocks=[o for o in doc.Objects if isinstance(o,Rhino.DocObjects.InstanceObject)];n=0;fail=[]
for o in blocks:
 ids=rs.ExplodeBlockInstance(o.Id,True)
 if ids:n+=1
 else:fail.append(str(o.Id))
frames=[];texts=[];flat=0;xf=G.Transform.PlanarProjection(G.Plane.WorldXY)
for o in list(doc.Objects):
 g=o.Geometry;name=dec(doc.Layers[o.Attributes.LayerIndex].Name)
 if isinstance(g,(G.Curve,G.Point)):
  b=g.GetBoundingBox(True)
  if abs(b.Min.Z)>1e-9 or abs(b.Max.Z)>1e-9:
   h=g.Duplicate();h.Transform(xf);doc.Objects.Replace(o.Id,h);flat+=1
 if isinstance(g,G.TextEntity):texts.append({'text':dec(g.PlainText),'p':[g.Plane.OriginX,g.Plane.OriginY]})
 if name=='建-图框':
  b=g.GetBoundingBox(True);ok,ps=g.TryGetPolyline();frames.append({'id':str(o.Id),'bbox':[[b.Min.X,b.Min.Y],[b.Max.X,b.Max.Y]],'closed':g.IsClosed,'points':[[p.X,p.Y] for p in ps]})
json.dump({'frames':frames,'texts':texts},open(root+'frames-texts.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
result={'blocks_exploded':n,'failed':fail,'flattened':flat,'frames':frames,'floor_labels':[t for t in texts if re.search(r'(?i)(B1|GF|[1-6]F|RF|平面)',t['text'])]}
