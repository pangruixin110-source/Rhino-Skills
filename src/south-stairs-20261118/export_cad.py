import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';d=Rhino.RhinoDoc.CreateHeadless(R+'cad-native.3dm');rows=[]
def walk(o,xf,layer,parent):
 g=o.Geometry;layer=d.Layers[o.Attributes.LayerIndex].FullPath if d.Layers[o.Attributes.LayerIndex].Name!='0' else layer
 if isinstance(o,Rhino.DocObjects.InstanceObject):
  for c in o.InstanceDefinition.GetObjects():walk(c,xf*o.InstanceXform,layer,parent or str(o.Id))
  return
 g=g.Duplicate();g.Transform(xf);b=g.GetBoundingBox(True);r={'id':str(o.Id),'parent':parent,'layer':layer,'type':str(g.ObjectType),'bbox':[b.Min.X,b.Min.Y,b.Max.X,b.Max.Y]}
 if isinstance(g,G.Curve):
  ts=g.DivideByCount(max(1,min(200,int(g.GetLength()/100))),True);r['points']=[[g.PointAt(t).X,g.PointAt(t).Y] for t in ts] if ts else [];r['closed']=g.IsClosed
 if isinstance(g,G.TextEntity):r['text']=g.PlainText
 rows.append(r)
for o in d.Objects:walk(o,G.Transform.Identity,d.Layers[o.Attributes.LayerIndex].FullPath,None)
json.dump(rows,open(R+'cad-flat.json','w'),ensure_ascii=False);result={'count':len(rows),'texts':[r for r in rows if 'text'in r]}
