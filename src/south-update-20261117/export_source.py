import Rhino,json,re,math
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-update-20261117/'
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
fr=json.load(open(root+'frames-texts.json',encoding='utf-8'))['frames'];mapping=[('B1',8,3800,-8300),('GF',7,4500,-4500),('1F',6,4800,0),('2F',5,3800,4800),('3F',4,3600,8600),('4F',3,3600,12200),('5F',2,3600,15800),('6F',1,3600,19400),('RF',0,0,23000)]
floors=[]
for name,j,h,z in mapping:floors.append({'name':name,'frame_index':j,'min':fr[j]['bbox'][0],'max':fr[j]['bbox'][1],'height':h,'z':z,'items':[],'door_groups':[]})
def floorof(g):
 p=g.GetBoundingBox(True).Center
 return next((f for f in floors if f['min'][0]-.01<=p.X<=f['max'][0]+.01 and f['min'][1]-.01<=p.Y<=f['max'][1]+.01),None)
def pts(c,f):
 ok,pl=c.TryGetPolyline()
 if not ok:
  cv=c.ToPolyline(.1,.01,0,0)
  if cv is not None:ok,pl=cv.TryGetPolyline()
  else:pl=[c.PointAt(t) for t in c.DivideByCount(max(2,min(10000,int(c.GetLength()/50)+1)),True)]
 return [[p.X-f['min'][0],p.Y-f['min'][1]] for p in pl]
rolemap={'建-墙-砖':'wall','建-柱-砼':'column','建-三维-栏杆':'railing'}
for f in floors:
 for name,role in (rolemap.items() if f['name']!='RF' else []):
  cs=[o.Geometry for o in doc.Objects if dec(doc.Layers[o.Attributes.LayerIndex].Name)==name and isinstance(o.Geometry,G.Curve) and floorof(o.Geometry)==f]
  joined=G.Curve.JoinCurves(cs,.01)
  for c in joined:f['items'].append({'role':role,'closed':c.IsClosed,'points':pts(c,f)})
# Right-hand slab frames have independent lower-left origins, including a 104mm row offset at 2F.
for name,j in [('B1',17),('GF',16),('1F',15),('2F',14),('3F',13),('4F',12),('5F',11),('6F',10),('RF',9)]:
 target=next(f for f in floors if f['name']==name);sfr={'min':fr[j]['bbox'][0]};a,b=fr[j]['bbox']
 for o in doc.Objects:
  g=o.Geometry;p=g.GetBoundingBox(True).Center
  if dec(doc.Layers[o.Attributes.LayerIndex].Name)=='0-楼板线' and isinstance(g,G.Curve) and a[0]<=p.X<=b[0] and a[1]<=p.Y<=b[1]:target['items'].append({'role':'slab','closed':g.IsClosed,'points':pts(g,sfr),'source':str(o.Id)})
f=Rhino.FileIO.File3dm.Read(root+'imported-original.3dm')
def leaves(g,xf):
 if isinstance(g,G.InstanceReferenceGeometry):
  d=f.InstanceDefinitions.FindId(g.ParentIdefId);out=[]
  for sid in d.GetObjectIds():out.extend(leaves(f.Objects.FindId(sid).Geometry,xf*g.Xform))
  return out
 h=g.Duplicate();h.Transform(xf);h.Transform(G.Transform.PlanarProjection(G.Plane.WorldXY));return [h]
def visit(o,xf,inherited=''):
 g=o.Geometry;name=dec(f.Layers.FindIndex(o.Attributes.LayerIndex).Name);name=inherited if name=='0' else name
 if isinstance(g,G.InstanceReferenceGeometry):
  d=f.InstanceDefinitions.FindId(g.ParentIdefId);x=xf*g.Xform
  if d.Name.upper().startswith('WINDOW'):
   box=G.BoundingBox.Empty
   for sid in d.GetObjectIds():box.Union(f.Objects.FindId(sid).Geometry.GetBoundingBox(True))
   ps=[G.Point3d(box.Min.X,box.Min.Y,0),G.Point3d(box.Max.X,box.Min.Y,0),G.Point3d(box.Max.X,box.Max.Y,0),G.Point3d(box.Min.X,box.Max.Y,0)]
   for p in ps:p.Transform(x);p.Z=0
   cv=G.PolylineCurve(ps+[ps[0]]);ff=floorof(cv)
   if ff and ff['name']!='RF':ff['items'].append({'role':'window','closed':True,'points':pts(cv,ff),'source':str(o.Attributes.ObjectId)})
   return
  children=[f.Objects.FindId(sid) for sid in d.GetObjectIds()]
  if name=='建-门' and not any(isinstance(c.Geometry,G.InstanceReferenceGeometry) for c in children):
   gs=leaves(g,xf);cs=[c for c in gs if isinstance(c,G.Curve)]
   if cs:
    ff=floorof(cs[0])
    if ff and ff['name']!='RF':
     data=[]
     for c in cs:
      r={'closed':c.IsClosed,'linear':c.IsLinear(.01),'points':pts(c,ff)}
      ok,a=c.TryGetArc()
      if ok:r['arc']={'center':[a.Center.X-ff['min'][0],a.Center.Y-ff['min'][1]],'radius':a.Radius,'ends':[[a.StartPoint.X-ff['min'][0],a.StartPoint.Y-ff['min'][1]],[a.EndPoint.X-ff['min'][0],a.EndPoint.Y-ff['min'][1]]],'angle':a.Angle}
      data.append(r)
     ff['door_groups'].append({'source':str(o.Attributes.ObjectId),'curves':data})
   return
  for c in children:visit(c,x,name)
 else:
  if name not in ['建-门','建-窗']:return
  h=g.Duplicate();h.Transform(xf);ff=floorof(h)
  if ff and isinstance(h,G.Curve):ff['items'].append({'role':'door_raw' if name=='建-门' else 'window_raw','closed':h.IsClosed,'points':pts(h,ff)})
for o in f.Objects:
 if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:visit(o,G.Transform.Identity)
for ff in floors:
 json.dump(ff,open(root+ff['name']+'-source.json','w',encoding='utf-8'),ensure_ascii=False)
result={ff['name']:{'items':dict(Counter(i['role'] for i in ff['items'])),'door_groups':len(ff['door_groups']),'arcs':sum('arc' in c for g in ff['door_groups'] for c in g['curves'])} for ff in floors}
json.dump(result,open(root+'export-counts.json','w',encoding='utf-8'),indent=2)
