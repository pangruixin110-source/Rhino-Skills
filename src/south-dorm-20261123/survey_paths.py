import Rhino,System,json,re,collections
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';f=Rhino.FileIO.File3dm.Read(R+'cad-native.3dm');lu={o.Attributes.ObjectId:o for o in f.Objects};leaves=[];instances=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or'')
def pts(c):
 ok,pl=c.TryGetPolyline()
 if not ok:
  q=c.ToPolyline(.2,.01,0,0);ok,pl=q.TryGetPolyline()
 return [[p.X,p.Y,p.Z]for p in pl]
def bbox(g):
 b=g.GetBoundingBox(True);return [list(b.Min),list(b.Max)]
def walk(o,x,parent='',inherited='',names=[],path=[]):
 g=o.Geometry;a=o.Attributes;layer=dec(f.Layers[a.LayerIndex].FullPath);layer=inherited if layer=='0'else layer
 if isinstance(g,G.InstanceReferenceGeometry):
  idef=next(i for i in f.AllInstanceDefinitions if i.Id==g.ParentIdefId);xf=x*g.Xform;key=path+[str(a.ObjectId)];world=g.Duplicate();world.Transform(x);instances.append({'path':key,'id':str(a.ObjectId),'parent':parent,'name':idef.Name,'layer':layer,'bbox':bbox(world),'definition':str(idef.Id)})
  for oid in idef.GetObjectIds():walk(lu[oid],xf,parent or str(a.ObjectId),layer,names+[idef.Name],key)
 else:
  g=g.Duplicate();g.Transform(x);row={'path':path,'id':str(a.ObjectId),'parent':parent,'names':names,'layer':layer,'type':g.GetType().Name,'bbox':bbox(g)}
  if isinstance(g,G.Curve):
   row.update(points=pts(g),closed=g.IsClosed,length=g.GetLength(),linear=g.IsLinear(.01));ok,arc=g.TryGetArc()
   if ok:row['arc']={'center':list(arc.Center),'radius':arc.Radius,'ends':[list(arc.StartPoint),list(arc.EndPoint)]}
  if isinstance(g,G.PolyCurve)and layer=='建-门':
   segs=[]
   for seg in g.DuplicateSegments():
    sr={'points':pts(seg),'linear':seg.IsLinear(.01),'closed':seg.IsClosed};ok,ar=seg.TryGetArc()
    if ok:sr['arc']={'center':list(ar.Center),'radius':ar.Radius,'ends':[list(ar.StartPoint),list(ar.EndPoint)]}
    segs.append(sr)
   row['segments']=segs
  if isinstance(g,G.TextEntity):row['text']=g.PlainText
  leaves.append(row)
for o in f.Objects:
 if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:walk(o,G.Transform.Identity)
base=Rhino.FileIO.File3dm.Read(R+'base.3dm');objects=[]
for o in base.Objects:
 a=o.Attributes;layer=base.Layers[a.LayerIndex].FullPath;b=o.Geometry.GetBoundingBox(True)
 if layer.startswith('AI建模')and b.Max.X>79000 and b.Min.X<102000 and b.Max.Y>87000 and b.Min.Y<105000 and b.Max.Z>8300:
  u=a.GetUserStrings();objects.append({'id':str(a.ObjectId),'type':o.Geometry.GetType().Name,'layer':layer,'name':a.Name,'bbox':bbox(o.Geometry),'users':{k:u[k]for k in u.AllKeys}})
j={'serial':doc.RuntimeSerialNumber,'cad_units':str(f.Settings.ModelUnitSystem),'cad_layers':list(set(r['layer']for r in leaves)),'instances':instances,'leaves':leaves,'base_candidates':objects};json.dump(j,open(R+'survey.json','w'),ensure_ascii=False,indent=2);result={'serial':doc.RuntimeSerialNumber,'cad_objects':len(leaves),'instances':len(instances),'cad_layers':j['cad_layers'],'base_candidates':len(objects)}
