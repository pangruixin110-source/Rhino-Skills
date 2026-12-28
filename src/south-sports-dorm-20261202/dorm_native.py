import Rhino, System, json, math, importlib.util, collections
from System.Drawing import Color
from pathlib import Path
G=Rhino.Geometry
R=Path('.//artifacts/south-sports-dorm-20261202')
P=json.loads((R/'dorm-build-plan.json').read_text())
assert not P['doors_unresolved']
F=Rhino.FileIO.File3dm.Read(str(R/'sports-partition-checkpoint.3dm'))
spec=importlib.util.spec_from_file_location('solid',str(Path.home()/'.codex/skills/rhino-planar-solids/scripts/planar_solids.py'))
solid=importlib.util.module_from_spec(spec);spec.loader.exec_module(solid)
T=.01
report={'new':[],'removed':[],'walls':[],'slabs':[],'stair_sets':[],'furniture':P['stats']['furniture']}
layers={l.FullPath:l for l in F.Layers}
dorm=layers['AI建模::宿舍']
def layer(full,color=(165,156,146)):
 if full in layers:return layers[full]
 parent,_,name=full.rpartition('::')
 l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();l.ParentLayerId=layers[parent].Id;l.Name=name;l.Color=Color.FromArgb(*color)
 F.Layers.Add(l);layers[full]=next(k for k in F.Layers if k.Id==l.Id)
 return layers[full]
root=dorm.FullPath
furn_root=layer(root+'::家具及设备')
role_to_layer={
 'wall_solid':('墙体',(209,208,201)), 'door_solid':('门',(118,85,66)),
 'window_simple':('窗',(93,162,183)), 'stair_solid':('楼梯',(182,178,168)),
 'stair_handrail':('扶手',(78,85,93)), 'stair_guardrail':('楼梯栏杆',(78,85,93)),
 'balcony_rail':('阳台栏杆',(111,122,132))}
def add(g,fl,role,name,template=None,dest=None,meta=None):
 assert g.IsValid,(fl,role,name,g.IsValidWithLog())
 if isinstance(g,G.Brep) and role not in ('balcony_rail',):
  assert g.IsSolid and not (g.DuplicateNakedEdgeCurves(True,True) or []),(fl,role,name)
  if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 a=template.Duplicate() if template is not None else Rhino.DocObjects.ObjectAttributes()
 a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+name;a.WireDensity=-1
 if dest is not None:a.LayerIndex=dest.Index
 elif role in role_to_layer:
  n,c=role_to_layer[role];a.LayerIndex=layer(root+'::'+n,c).Index
 a.ObjectColor=Color.FromArgb(74,126,149) if role=='window_simple' else a.ObjectColor
 if role=='window_simple':a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromObject
 for k,v in {'AIRun':'south-sports-dorm-20261202','AIRole':role,'AIFloor':fl,'BuildingZone':'Dormitory','SourceCADMailUID':186,**(meta or {})}.items():a.SetUserString(k,str(v))
 sid=F.Objects.AddBrep(g,a);assert sid!=System.Guid.Empty
 report['new'].append(dict(id=str(sid),floor=fl,role=role,name=name))
 return sid
def polygon_curve(ps,z):
 # Remove consecutive coincident vertices while retaining true corner positions.
 points=[]
 for x,y in ps:
  q=G.Point3d(x,y,z)
  if not points or q.DistanceTo(points[-1])>1e-7:points.append(q)
 c=G.PolylineCurve(points)
 assert c.IsValid and c.IsClosed
 return c
def face(poly,z):
 return solid.create_planar_cap(poly,z,T)[0]
def vol(g):
 v=G.VolumeMassProperties.Compute(g,True,False,False,False)
 assert v
 return abs(v.Volume)
def prism(poly,lo,hi):
 b=face(poly,lo)
 g=b.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0,0,lo),G.Point3d(0,0,hi)),True)
 assert g and g.IsValid and g.IsSolid
 if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 expect=G.AreaMassProperties.Compute(b).Area*(hi-lo)
 assert abs(vol(g)-expect)<max(1,expect*1e-7)
 return g
def box(x0,y0,x1,y1,z0,z1):
 assert x1>x0 and y1>y0 and z1>z0
 return G.BoundingBox(G.Point3d(x0,y0,z0),G.Point3d(x1,y1,z1)).ToBrep()
def bbox_overlap(a,b):
 return all(min(a.Max[i],b.Max[i])-max(a.Min[i],b.Min[i])>T for i in range(3))
def subtract(g,cut):
 if not bbox_overlap(g.GetBoundingBox(True),cut.GetBoundingBox(True)):return [g],0
 hit=G.Brep.CreateBooleanIntersection(g,cut,T)
 if not hit:return [g],0
 v=sum(vol(b) for b in hit)
 if v<1:return [g],0
 remainder=list(G.Brep.CreateBooleanDifference(g,cut,T) or [])
 v0=vol(g);remain=sum(vol(b) for b in remainder)
 assert abs(v0-remain-v)<max(45,v0*1e-6),(vol(g),v,remain)
 assert all(b.IsValid and b.IsSolid for b in remainder)
 return remainder,v
def solid_as_brep(o):
 g=o.Geometry
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 assert isinstance(g,G.Brep) and g.IsSolid
 return g
old=list(F.Objects)
# Restrict edits to former generated dormitory objects at/above its 3F entry deck.
replacement_layers={root+'::'+n for n in ('墙体','门','窗','楼梯','扶手','楼梯栏杆','阳台栏杆')}
for o in old:
 a=o.Attributes;l=F.Layers[a.LayerIndex].FullPath
 if l not in replacement_layers or a.GetUserString('BuildingZone')!='Dormitory':continue
 if a.GetUserString('AIFloor') not in {'3F','4F','5F','6F','RF'}:continue
 oid=a.ObjectId
 assert F.Objects.Delete(oid);report['removed'].append(str(oid))
manual_slabs=[]
for o in F.Objects:
 a=o.Attributes
 if F.Layers[a.LayerIndex].FullPath!='宿舍2::阳台构件':continue
 g=o.Geometry.ToBrep() if isinstance(o.Geometry,G.Extrusion) else o.Geometry
 if isinstance(g,G.Brep) and g.IsSolid:manual_slabs.append(g)
for sl in P['slabs']:
 sid=System.Guid(sl['source']);obj=F.Objects.FindId(sid)
 assert obj
 fl,lo,hi=sl['floor'],sl['lo'],sl['hi']
 new=[prism(p,lo,hi) for p in sl['add']]
 existing=[]
 if fl=='3F':
  existing=[solid_as_brep(obj)]
  initial=vol(existing[0])+sum(vol(b) for b in new)
  cut_volume=0
  for p in sl['trim']:
   cut=prism(p,lo-30,hi+30)
   updated=[]
   for x in existing:
    rr0,v0=subtract(x,cut);updated.extend(rr0);cut_volume+=v0
   existing=updated
 untrimmed=sum(vol(b) for b in existing+new)
 expected=initial-cut_volume if fl=='3F' else sl['expected_mm2']*(hi-lo)
 assert abs(untrimmed-expected)<max(3000,expected*4e-6),(fl,lo,hi,untrimmed,expected)
 # Manually modelled balcony aprons remain on the exact source GUIDs.
 # Deduct their actual solid intersections only from the new slab additions.
 removed_manual=0
 for cut in manual_slabs:
  rest=[]
  for b in new:
   remain,v=subtract(b,cut);rest.extend(remain);removed_manual+=v
  new=rest
 for b in existing:
  add(b,fl,obj.Attributes.GetUserString('AIRole'),obj.Attributes.Name or '原共用板',obj.Attributes,meta={'SlabFrom':sl['source'],'BuildingZone':obj.Attributes.GetUserString('BuildingZone')})
 for b in new:
  add(b,fl,obj.Attributes.GetUserString('AIRole'),'宿舍楼板',obj.Attributes,dest=layers[root+'::楼板'],meta={'SlabFrom':sl['source'],'FloorBottom':lo,'FloorTop':hi})
 assert F.Objects.Delete(sid);report['removed'].append(str(sid))
 report['slabs'].append(dict(floor=fl,lo=lo,hi=hi,pieces=len(existing+new),volume_mm3=sum(vol(b) for b in existing+new),deducted_manual_apron_mm3=removed_manual))
(R/'dorm-progress.json').write_text(json.dumps(dict(stage='slabs',slabs=len(report['slabs']))))
# Build the standard wall shell once, retain differential caps and exact room loops.
walltemplates=[]
for i,row in enumerate(P['components']):
 stages=row['stage'];faces=[]
 for lv in stages['levels']:
  for poly in lv['polygons']:
   for ps in [poly['outer'],*poly['holes']]:
    c=polygon_curve(ps,lv['z0'])
    for q in c.DuplicateSegments():faces.append(G.Surface.CreateExtrusion(q,G.Vector3d(0,0,lv['z1']-lv['z0'])).ToBrep())
 for cap in stages['caps']:
  for p in cap['polygons']:faces.append(face(p,cap['z']))
 bs=list(G.Brep.JoinBreps(faces,T) or [])
 assert bs and all(b.IsValid and b.IsSolid for b in bs),('wall shell',i,[(b.IsValid,b.IsSolid,b.Faces.Count) for b in bs])
 area0=sum(G.AreaMassProperties.Compute(f).Area for f in faces)
 for b in bs:
  b.MergeCoplanarFaces(T)
  assert b.IsValid and b.IsSolid
  assert b.Transform(G.Transform.Translation(*row['origin'],0))
 assert abs(sum(vol(b) for b in bs)-stages['expected_volume'])<max(2,stages['expected_volume']*1e-6),i
 assert abs(sum(G.AreaMassProperties.Compute(b).Area for b in bs)-area0)<max(2,area0*1e-6),i
 walltemplates.extend(bs)
(R/'dorm-progress.json').write_text(json.dumps(dict(stage='wall templates',walls=len(walltemplates))))
palette={'书桌':(184,137,90),'椅子':(113,153,174),'床':(121,156,171),'水池':(219,225,228),'坐便器':(235,232,222),'淋浴':(105,147,166),'洗衣机':(213,216,223),'空调机位':(160,169,175),'阳台柜':(184,168,141)}
def cylinder(a,b,rad):
 p=G.Point3d(*a);q=G.Point3d(*b);v=q-p
 return G.Cylinder(G.Circle(G.Plane(p,v),rad),v.Length).ToBrep(True,True)
def fixtures(row,z,fl):
 n=row['kind'];x0,y0,x1,y1=row['bbox'];w=x1-x0;d=y1-y0;x=(x0+x1)/2;y=(y0+y1)/2
 lay=layer(furn_root.FullPath+'::'+n,palette[n])
 def put(g):
  add(g,fl,'furniture',n,dest=lay,meta={'FurnitureType':n,'CADInstance':'/'.join(row['source'])})
 def block(a,b,c,e,lo,hi):put(box(a,b,c,e,z+lo,z+hi))
 if n=='书桌':
  block(x0,y0,x1,y1,710,750)
  for yy in [y0+45,y1-45]:
   for xx in [x0+45,x1-45]:block(xx-20,yy-20,xx+20,yy+20,0,710)
 elif n=='椅子':
  block(x0,y0,x1,y1,415,460)
  block(x0,y0,x0+32,y1,460,835)
  for xx in [x0+40,x1-40]:
   for yy in [y0+40,y1-40]:block(xx-16,yy-16,xx+16,yy+16,0,415)
 elif n=='床':
  block(x0,y0,x1,y1,0,320);block(x0+28,y0+28,x1-28,y1-28,320,475)
 elif n=='水池':
  block(x0,y0,x1,y1,0,780)
  # Four rim pieces with a 100 mm recess to make the basin legible.
  block(x0,y0,x1,y0+40,780,880);block(x0,y1-40,x1,y1,780,880)
  block(x0,y0+40,x0+40,y1-40,780,880);block(x1-40,y0+40,x1,y1-40,780,880)
 elif n=='坐便器':
  block(x0,y0+65,x0+w*.29,y1-65,100,770)
  put(cylinder((x,y,z),(x,y,z+440),min(w,d)*.4))
 elif n=='淋浴':
  block(x0,y0,x1,y1,0,25)
  put(cylinder((x,y,z+25),(x,y,z+2050),12))
  put(cylinder((x,y,z+2020),(x+95,y,z+2020),11))
  put(cylinder((x+95,y,z+1980),(x+95,y,z+2020),42))
 elif n=='洗衣机':
  block(x0,y0,x1,y1,0,850)
  put(cylinder((x,y,z+850),(x,y,z+865),min(w,d)*.36))
 elif n=='空调机位':
  block(x0,y0,x1,y1,150,720)
  yy=y0 if y<95000 else y1
  dy=-15 if y<95000 else 15
  put(cylinder((x,yy,z+430),(x,yy+dy,z+430),min(w,570)*.33))
 else:block(x0,y0,x1,y1,0,900)
def leaf(pa,pb,z,t,h,start=0,end=1,off=0):
 dx,dy=pb[0]-pa[0],pb[1]-pa[1];L=math.hypot(dx,dy);ux,uy=dx/L,dy/L;nx,ny=-uy,ux
 an=(pa[0]+dx*start+nx*off,pa[1]+dy*start+ny*off)
 bn=(pa[0]+dx*end+nx*off,pa[1]+dy*end+ny*off)
 ps=[(an[0]+nx*t/2,an[1]+ny*t/2),(bn[0]+nx*t/2,bn[1]+ny*t/2),(bn[0]-nx*t/2,bn[1]-ny*t/2),(an[0]-nx*t/2,an[1]-ny*t/2)]
 return prism({'outer':ps+[ps[0]],'holes':[]},z,z+h)
def flight(x,y,dx,dy,n,width,z,h):
 ps=[G.Point3d(x,y,z)]
 for k in range(n-1):
  z1=z+(k+1)*h
  ps.extend([G.Point3d(x+k*dx,y+k*dy,z1),G.Point3d(x+(k+1)*dx,y+(k+1)*dy,z1)])
 xx=x+(n-1)*dx;yy=y+(n-1)*dy
 ps.extend([G.Point3d(xx,yy,z+(n-1)*h-300),G.Point3d(x,y,z-300),ps[0]])
 c=G.PolylineCurve(ps)
 f=G.Brep.CreatePlanarBreps(c,T)[0]
 g=f.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(*width)),True)
 assert g.IsValid and g.IsSolid
 return g
offx,offy=-.20812734,.77292689
def xy(x,y):return (x+offx,y+offy)
levels={'3F':8600,'4F':12200,'5F':15800,'6F':19400}
for fl,z in levels.items():
 for i,b in enumerate(walltemplates):
  g=b.DuplicateBrep();g.Transform(G.Transform.Translation(0,0,z))
  add(g,fl,'wall_solid','宿舍墙',meta={'Component':i,'TopZ':z+3300})
 for q in P['windows']:
  add(leaf(q['a'],q['b'],z+1200,18,1200,.002,.998),fl,'window_simple','楼梯间窗')
 for q in P['doors']:
  pa,pb=q['a'],q['b'];kind=q['kind']
  if kind=='推拉门':
   for s0,s1,offset in [(0.006,.513,-18),(.487,.994,18)]:
    add(leaf(pa,pb,z+10,30,2170,s0,s1,offset),fl,'door_solid',kind)
  else:
   add(leaf(pa,pb,z+12,25,2170,.01,.99),fl,'door_solid',kind)
 for q in P['furniture']:fixtures(q,z,fl)
 for i,ps in enumerate(P['rails']):
  # The outer CAD railing edge establishes slab extent. Keep the guard face just inside it.
  bb=[min(v[0] for v in ps),min(v[1] for v in ps),max(v[0] for v in ps),max(v[1] for v in ps)]
  c=G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps])
  for j,line in enumerate(c.DuplicateSegments()):
   if line.GetLength()<90:continue
   g=G.Surface.CreateExtrusion(line,G.Vector3d(0,0,1100)).ToBrep()
   add(g,fl,'balcony_rail','栏杆',meta={'CADRail':i,'Segment':j})
 h=3600/22
 cores=[
  ('西梯',[(80748,99717,0,260,7,(1340,0,0),0,'right'),
          (82148,101217,260,0,4,(0,1400,0),7,'left'),
          (83108,101277,0,-260,7,(1340,0,0),11,'left'),
          (82928,98317,-260,0,4,(0,1340,0),18,'right')],
   [(80748,101277,82148,102617,7),(82928,101277,84448,102617,11),(82928,98317,84448,99717,18)]),
  ('东梯',[(97848,98617,0,270,11,(1390,0,0),0,'right'),
          (99358,101317,0,-270,11,(1390,0,0),11,'left')],
   [(97848,101317,100748,102617,11)])]
 for name,runs,landings in cores:
  for i,(x,y,dx,dy,n,w,start,side) in enumerate(runs):
   x,y=xy(x,y)
   add(flight(x,y,dx,dy,n,w,z+start*h,h),fl,'stair_solid',name+'梯段',meta={'Risers':n,'StartingRiser':start,'Rise':h})
   railoff=.968 if side=='right' else .032
   x+=w[0]*railoff;y+=w[1]*railoff
   count=n-1
   az=z+(start+1)*h+1050
   bz=z+(start+n)*h+1050
   add(cylinder((x,y,az),(x+dx*count,y+dy*count,bz),24),fl,'stair_handrail',name+'扶手')
   for k in [0,*range(3,count,3),count]:
    xx=x+dx*k;yy=y+dy*k
    floorz=z+(start+min(k+1,n-1))*h
    rz=az+(bz-az)*k/count
    add(cylinder((xx,yy,floorz),(xx,yy,rz),14),fl,'stair_guardrail',name+'栏杆立柱')
  for x,y,xx,yy,k in landings:
   a,b=xy(x,y);c,d=xy(xx,yy)
   add(box(a,b,c,d,z+k*h-300,z+k*h),fl,'stair_solid',name+'平台')
  report['stair_sets'].append(dict(floor=fl,core=name,risers=sum(a[4] for a in runs),top=z+3600))
 (R/'dorm-progress.json').write_text(json.dumps(dict(stage='floor build',floor=fl,new=len(report['new']))))
report['wall_templates']=len(walltemplates)
output=R/'combined-candidate.3dm'
assert not output.exists() and F.Write(str(output),8)
(R/'dorm-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
result={'path':str(output),'removed':len(report['removed']),'new':len(report['new']),'walls':len(walltemplates),'stairs':len(report['stair_sets'])}
