import Rhino,System,json,re,collections,os
G=Rhino.Geometry;W='.//artifacts/south-update-20261125/';f=Rhino.FileIO.File3dm.Read(W+'cad-native.3dm');lu={o.Attributes.ObjectId:o for o in f.Objects};defs={df.Id:df for df in f.AllInstanceDefinitions};leaves=[];instances=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or'')
def pts(c):
 ok,pl=c.TryGetPolyline()
 if not ok:
  cv=c.ToPolyline(.1,.01,0,0)
  if cv is not None:ok,pl=cv.TryGetPolyline()
  else:
   ts=c.DivideByCount(max(2,min(10000,int(c.GetLength()/50)+1)),True);pl=[c.PointAt(t)for t in ts]if ts else[c.PointAtStart,c.PointAtEnd]
 return [[p.X,p.Y,p.Z]for p in pl]
def bbox(g):
 b=g.GetBoundingBox(True);return [list(b.Min),list(b.Max)]
def walk(o,xf,inherited='',names=[],path=[]):
 a=o.Attributes;g=o.Geometry;layer=dec(f.Layers[a.LayerIndex].FullPath);layer=inherited if layer=='0'else layer
 if isinstance(g,G.InstanceReferenceGeometry):
  df=defs[g.ParentIdefId];key=path+[str(a.ObjectId)];instances.append({'path':key,'id':str(a.ObjectId),'name':df.Name,'layer':layer,'definition':str(df.Id)})
  for oid in df.GetObjectIds():walk(lu[oid],xf*g.Xform,layer,names+[df.Name],key)
 else:
  g=g.Duplicate();g.Transform(xf);r={'id':str(a.ObjectId),'path':path,'names':names,'layer':layer,'type':g.GetType().Name,'bbox':bbox(g)}
  if isinstance(g,G.Curve):
   r.update(points=pts(g),closed=g.IsClosed,linear=g.IsLinear(.01),length=g.GetLength());ok,arc=g.TryGetArc()
   if ok:r['arc']={'center':list(arc.Center),'radius':arc.Radius,'ends':[list(arc.StartPoint),list(arc.EndPoint)],'angle':arc.Angle}
   if isinstance(g,G.PolyCurve):
    ss=[]
    for seg in g.DuplicateSegments():
     sr={'points':pts(seg),'linear':seg.IsLinear(.01),'closed':seg.IsClosed};ok,ar=seg.TryGetArc()
     if ok:sr['arc']={'center':list(ar.Center),'radius':ar.Radius,'ends':[list(ar.StartPoint),list(ar.EndPoint)]}
     ss.append(sr)
    r['segments']=ss
  if isinstance(g,G.TextEntity):r['text']=g.PlainText;r['position']=list(g.Plane.Origin)
  leaves.append(r)
for o in f.Objects:
 if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:walk(o,G.Transform.Identity)
frames=[r for r in leaves if '图框'in r['layer']];texts=[r for r in leaves if 'text'in r];json.dump({'leaves':leaves,'instances':instances,'frames':frames,'texts':texts,'layers':list(set(r['layer']for r in leaves))},open(W+'cad-survey.json','w'),ensure_ascii=False,indent=2)
base=Rhino.FileIO.File3dm.Read(W+'base.3dm');bdefs={df.Id:df for df in base.AllInstanceDefinitions};bl={o.Attributes.ObjectId:o for o in base.Objects}
def bb(g,xf=G.Transform.Identity):
 if isinstance(g,G.InstanceReferenceGeometry):
  result=G.BoundingBox.Empty
  for oid in bdefs[g.ParentIdefId].GetObjectIds():result.Union(bb(bl[oid].Geometry,xf*g.Xform))
  return result
 h=g.Duplicate();h.Transform(xf);return h.GetBoundingBox(True)
rows=[]
for o in base.Objects:
 a=o.Attributes
 if a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:continue
 b=bb(o.Geometry);u=a.GetUserStrings();rows.append({'id':str(a.ObjectId),'type':o.Geometry.GetType().Name,'layer':base.Layers[a.LayerIndex].FullPath,'users':{k:u[k]for k in u.AllKeys},'bbox':[list(b.Min),list(b.Max)],'crc':o.Geometry.DataCRC(0)})
json.dump(rows,open(W+'baseline-objects.json','w'),ensure_ascii=False,indent=2);result={'serial':doc.RuntimeSerialNumber,'base':doc.Path,'cad_leaves':len(leaves),'instances':len(instances),'frames':[{'id':r['id'],'bbox':r['bbox'],'closed':r.get('closed')}for r in frames],'texts':[{'text':r['text'],'bbox':r['bbox']}for r in texts],'layers':dict(collections.Counter(r['layer']for r in leaves)),'baseline_count':len(rows)}
