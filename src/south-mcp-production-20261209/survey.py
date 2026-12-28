from pathlib import Path
import Rhino,json,collections
G=Rhino.Geometry
w=Path('.//artifacts/south-mcp-production-20261209')
d=Rhino.FileIO.File3dm.Read(str(w/'cad-native.3dm'))
bpath=Path.home()/'Desktop/rhino建模文件/南方某小学/20261209-南方某小学-墙门窗及运动场楼板审阅-Rhino8.3dm'
base=Rhino.FileIO.File3dm.Read(str(bpath))
rows=[]
for o in base.Objects:
 a=o.Attributes; l=base.Layers[a.LayerIndex].FullPath
 if not l.startswith('AI建模::') or a.IsInstanceDefinitionObject:continue
 g=o.Geometry;bb=g.GetBoundingBox(True)
 u=a.GetUserStrings()
 rows.append(dict(id=str(a.ObjectId),layer=l,name=a.Name,attrs={k:u[k] for k in u.AllKeys},box=[[q.X,q.Y,q.Z] for q in (bb.Min,bb.Max)],type=str(g.GetType().Name)))
(w/'base-index.json').write_text(json.dumps(rows,ensure_ascii=False))
labels=[];frames=[]
for o in d.Objects:
 a=o.Attributes;l=d.Layers[a.LayerIndex].FullPath;g=o.Geometry
 if a.IsInstanceDefinitionObject:continue
 if isinstance(g,G.TextEntity) and l=='0':
  q=g.Plane.Origin;labels.append((q.X,q.Y,g.PlainText))
 if l in ('建-图框','建-框') and isinstance(g,G.Curve):
  bb=g.GetBoundingBox(True)
  frames.append(dict(id=str(a.ObjectId),origin=[bb.Min.X,bb.Min.Y],max=[bb.Max.X,bb.Max.Y]))
for b in frames:
 x,y=b['origin'];u,v=b['max']
 floors=['B1','GF','1F','2F','3F','4F','5F','6F','RF']
 k=min(range(9),key=lambda i:abs(y-[-1769150,-1928678,-2088206,-2258507,-2428911,-2612195,-2803676,-2995158,-3186639][i]))
 b['floor']=floors[k]
 b['role']={-126282:'slab',41918:'wall',210118:'stairs',378318:'landscape',714718:'dorm' if b['floor']=='3F' else 'sports'}[round(x)]
 b['titles']=list(dict.fromkeys(t for a,c,t in labels if x<=a<u and y<=c<v and c-y<16000))
(w/'frames.json').write_text(json.dumps(frames,ensure_ascii=False,indent=2))
defs={v.Id:v for v in d.AllInstanceDefinitions}
objects={o.Attributes.ObjectId:o for o in d.Objects}
leaves=collections.defaultdict(list)
focus={
 'slab':{'0-楼板线'},'wall':{'建-墙-砖','建-门','建-窗','A_DOOR(门)','建-三维-窗框','建-三维-玻璃'},
 'stairs':{'建-楼梯','STAIR'},'landscape':{'0-景观台阶','建-三维-栏杆'},
 'sports':{'Z-SITE-SPRT(体育活动场地)','面积','景观-地砖','16-FURNITURE','0'}}
def walk(o,xf,path=(),names=(),inherited=''):
 a=o.Attributes;g=o.Geometry;l=d.Layers[a.LayerIndex].FullPath
 if l=='0' and inherited:l=inherited
 if isinstance(g,G.InstanceReferenceGeometry):
  if len(path)>12:return
  df=defs[g.ParentIdefId]
  for oid in df.GetObjectIds():walk(objects[oid],xf*g.Xform,path+(str(a.ObjectId),),names+(df.Name,),l)
 elif isinstance(g,G.Curve):
  c=g.DuplicateCurve();c.Transform(xf);bb=c.GetBoundingBox(True);p=bb.Center
  frame=next((b for b in frames if b['origin'][0]-.02<=p.X<=b['max'][0]+.02 and b['origin'][1]-.02<=p.Y<=b['max'][1]+.02),None)
  if not frame or l in ('建-图框','建-框'):return
  role=frame['role'];ox,oy=frame['origin']
  if role in focus and l not in focus[role]:return
  ok,pts=c.TryGetPolyline()
  if not ok:
   t=c.Domain;pts=[c.PointAt(t.ParameterAt(i/64.0)) for i in range(65)]
  rec=dict(id=str(a.ObjectId),path=path,names=names,layer=l,type=str(c.GetType().Name),closed=c.IsClosed,xy=[[p.X-ox,p.Y-oy] for p in pts],length=c.GetLength(),bbox=[[bb.Min.X,bb.Min.Y,bb.Min.Z],[bb.Max.X,bb.Max.Y,bb.Max.Z]])
  ok,arc=c.TryGetArc(.00001)
  if ok:rec['arc']=dict(center=[arc.Center.X-ox,arc.Center.Y-oy],radius=arc.Radius,ends=[rec['xy'][0],rec['xy'][-1]])
  leaves[role+'-'+frame['floor']].append(rec)
for o in d.Objects:
 if not o.Attributes.IsInstanceDefinitionObject:walk(o,G.Transform.Identity)
(w/'vectors.json').write_text(json.dumps(leaves,ensure_ascii=False))
result=dict(frames=len(frames),drawings={k:len(v) for k,v in leaves.items()},base_ai_count=len(rows))
