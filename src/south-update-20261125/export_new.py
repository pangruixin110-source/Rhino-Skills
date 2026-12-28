import Rhino,json,math,collections
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';f=Rhino.FileIO.File3dm.Read(R+'cad-native.3dm');frames=json.load(open(R+'frame-map.json'));stairs=json.load(open(R+'grandstairs-lines.json'));Z={'B1':-8300,'GF':-4500,'1F':0,'2F':4800,'3F':8600,'4F':12400,'5F':16200,'6F':20000,'RF':23500};names=list(Z);floors={q['floor']:dict(q,z=Z[q['floor']],height=Z[names[names.index(q['floor'])+1]]-Z[q['floor']],items=[],door_groups=[])for q in frames};wallcs=collections.defaultdict(list)
def which(g):
 p=g.GetBoundingBox(True).Center
 return next((a for a in floors.values()if a['origin'][0]-.1<=p.X<=a['origin'][0]+168200.1 and a['origin'][1]-.1<=p.Y<=a['origin'][1]+118800.1),None)
def ps(c,fl):
 ok,pl=c.TryGetPolyline()
 if not ok:
  p=c.ToPolyline(.05,.005,0,0);ok,pl=p.TryGetPolyline()if p else(False,None)
  if not ok:pl=[c.PointAt(t)for t in c.DivideByCount(max(2,int(c.GetLength()/25)),True)]
 return [[p.X-fl['origin'][0],p.Y-fl['origin'][1]]for p in pl]
def data(c,fl):
 d={'closed':c.IsClosed,'linear':c.IsLinear(.01),'points':ps(c,fl)};ok,a=c.TryGetArc()
 if ok:d['arc']={'center':[a.Center.X-fl['origin'][0],a.Center.Y-fl['origin'][1]],'radius':a.Radius,'ends':[[a.StartPoint.X-fl['origin'][0],a.StartPoint.Y-fl['origin'][1]],[a.EndPoint.X-fl['origin'][0],a.EndPoint.Y-fl['origin'][1]]]}
 if isinstance(c,G.PolyCurve):d['segments']=[data(s,fl)for s in c.DuplicateSegments()]
 return d
def flat(o,xf):
 g=o.Geometry
 if isinstance(g,G.InstanceReferenceGeometry):
  d=f.InstanceDefinitions.FindId(g.ParentIdefId);return [h for sid in d.GetObjectIds()for h in flat(f.Objects.FindId(sid),xf*g.Xform)]
 h=g.Duplicate();h.Transform(xf);h.Transform(G.Transform.PlanarProjection(G.Plane.WorldXY));return[h]
exclude={fl:{(x['id'],tuple(x['path']))for x in rows}for fl,rows in stairs.items()}
def visit(o,xf,path=(),inherit=''):
 g=o.Geometry;layer=f.Layers.FindIndex(o.Attributes.LayerIndex).Name;layer=inherit if layer=='0'else layer
 if isinstance(g,G.InstanceReferenceGeometry):
  idef=f.InstanceDefinitions.FindId(g.ParentIdefId);children=[f.Objects.FindId(s)for s in idef.GetObjectIds()];x=xf*g.Xform;p=path+(str(o.Attributes.ObjectId),)
  if idef.Name.upper().startswith('WINDOW'):
   bb=G.BoundingBox.Empty
   for ch in children:bb.Union(ch.Geometry.GetBoundingBox(True))
   pts=[G.Point3d(bb.Min.X,bb.Min.Y,0),G.Point3d(bb.Max.X,bb.Min.Y,0),G.Point3d(bb.Max.X,bb.Max.Y,0),G.Point3d(bb.Min.X,bb.Max.Y,0)]
   for a in pts:a.Transform(x);a.Z=0
   c=G.PolylineCurve(pts+[pts[0]]);fl=which(c)
   if fl:fl['items'].append(dict(data(c,fl),role='window',source=str(o.Attributes.ObjectId),curves=[data(h,fl)for h in flat(o,xf)if isinstance(h,G.Curve)]))
   return
  if layer in ['建-门','A_DOOR(门)']and not any(isinstance(ch.Geometry,G.InstanceReferenceGeometry)for ch in children):
   cs=[h for h in flat(o,xf)if isinstance(h,G.Curve)];fl=which(cs[0])if cs else None
   if fl:fl['door_groups'].append({'source':str(o.Attributes.ObjectId),'name':idef.Name,'curves':[data(c,fl)for c in cs]})
   return
  for ch in children:visit(ch,x,p,layer)
 elif isinstance(g,G.Curve)and layer in ['建-墙-砖','建-窗','建-门','A_DOOR(门)']:
  c=g.DuplicateCurve();c.Transform(xf);fl=which(c)
  if not fl:return
  if layer=='建-墙-砖':
   if (str(o.Attributes.ObjectId),path)not in exclude.get(fl['floor'],set()):wallcs[fl['floor']].append(c)
  else:fl['items'].append(dict(data(c,fl),role='window_raw'if layer=='建-窗'else'door_raw',source=str(o.Attributes.ObjectId)))
for o in f.Objects:
 if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:visit(o,G.Transform.Identity)
report={}
for fl in floors.values():
 cs=wallcs[fl['floor']];joined=G.Curve.JoinCurves(cs,.01)
 fl['items'] +=[dict(data(c,fl),role='wall')for c in joined]
 json.dump(fl,open(R+fl['floor']+'-source.json','w'),ensure_ascii=False)
 report[fl['floor']]={'raw_walls':len(cs),'joined_walls':len(joined),'closed_wall_profiles':sum(c.IsClosed for c in joined),'items':dict(collections.Counter(i['role']for i in fl['items'])),'door_groups':len(fl['door_groups'])}
json.dump(report,open(R+'export-counts.json','w'),indent=2);result=report
