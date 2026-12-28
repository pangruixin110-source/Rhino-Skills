FLOOR='RF'
import Rhino,System,json,importlib.util,math,re
from collections import Counter
G=Rhino.Geometry;root='.//artifacts/south-multifloor-20261105/';run='south-multifloor-20261105';tol=.01
p=json.load(open(root+FLOOR+'-plan.json'));src=json.load(open(root+FLOOR+'-source.json'));z=p['z'];h=p['height'];mi=src['min'];ma=src['max'];pending=[];blockpending=[];warnings=[]
assert not any(o.Attributes.GetUserString('AIRun')==run and o.Attributes.GetUserString('AIFloor')==FLOOR for o in doc.Objects)
s=importlib.util.spec_from_file_location('shells','/.codex/skills/rhino-operation/scripts/wall_shells.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
def cv(r,z0=0):return G.PolylineCurve([G.Point3d(a[0],a[1],z0) for a in r])
def keep(b,layer,role,solid=False,meta=None):
 if b is None or not b.IsValid or (solid and not b.IsSolid):raise Exception('Invalid '+role)
 bb=b.GetBoundingBox(True)
 if bb.Min.X<-.02 or bb.Min.Y<-.02 or bb.Max.X>168200.02 or bb.Max.Y>118800.02:raise Exception('Outside frame '+role)
 pending.append((b,layer,role,solid,meta or {}))
for j,c in enumerate(p['components']):
 bs=m.build_wall_shell_with_staged_fallback(c)
 if len(bs)>1:warnings.append({'wall':j,'closed_parts':len(bs)})
 for b in bs:b.Transform(G.Transform.Translation(0,0,z));keep(b,'建-墙-砖','wall_solid',True)
# Exact source columns. Explicit world +Z avoids reversed source curve normals.
if FLOOR!='RF':
 li=next(l.Index for l in doc.Layers if dec(l.Name)=='建-柱-砼');cs=[]
 for o in doc.Objects:
  if o.Attributes.LayerIndex!=li or not isinstance(o.Geometry,G.Curve):continue
  bb=o.Geometry.GetBoundingBox(True);cen=bb.Center
  if mi[0]<=cen.X<=ma[0] and mi[1]<=cen.Y<=ma[1]:cs.append(o.Geometry)
 seen=set()
 for c in G.Curve.JoinCurves(cs,tol):
  if not c.IsClosed:warnings.append({'open_column_length':c.GetLength()});continue
  amp=G.AreaMassProperties.Compute(c)
  if amp is None:continue
  bb=c.GetBoundingBox(True);key=tuple(round(v,2) for v in [bb.Min.X,bb.Min.Y,bb.Max.X,bb.Max.Y,amp.Area,c.GetLength()])
  if key in seen:continue
  seen.add(key);cc=c.DuplicateCurve();cc.Transform(G.Transform.Translation(-mi[0],-mi[1],z))
  fs=G.Brep.CreatePlanarBreps(cc,tol)
  if not fs:raise Exception('Column cap failed')
  for f in fs:keep(f.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0,0,0),G.Point3d(0,0,4800)),True),'建-柱-砼','column_solid',True)
# Shared definitions: all definition geometry is a surface; instances inherit target floor layer.
for role,layer,polygons in [('window_plane','建-窗',p['windows'])]:
 for poly in polygons:
  ps=poly['outer'][:-1];edges=[G.Line(G.Point3d(*a,0),G.Point3d(*ps[(i+1)%len(ps)],0)) for i,a in enumerate(ps)]
  # Rectangular original block contours: connect midpoints of opposite short sides.
  if len(edges)==4:
   k=min(range(4),key=lambda i:edges[i].Length);a=edges[k].PointAt(.5);b=edges[(k+2)%4].PointAt(.5)
  else:
   u=max(edges,key=lambda e:e.Length).Direction;u.Unitize();v=G.Vector3d(-u.Y,u.X,0);us=[a[0]*u.X+a[1]*u.Y for a in ps];vs=[a[0]*v.X+a[1]*v.Y for a in ps];mid=(min(vs)+max(vs))/2;a=G.Point3d(u.X*min(us)+v.X*mid,u.Y*min(us)+v.Y*mid,0);b=G.Point3d(u.X*max(us)+v.X*mid,u.Y*max(us)+v.Y*mid,0)
  a.Z=z+900;b.Z=z+900;blockpending.append((a,b,h-1850,layer,role))
for ps in p['doors']:blockpending.append((G.Point3d(ps[0][0],ps[0][1],z),G.Point3d(ps[-1][0],ps[-1][1],z),2200,'建-门','door_plane'))
# Railing curves are trimmed against each source frame before extrusion.
if FLOOR!='RF':
 li=next(l.Index for l in doc.Layers if dec(l.Name)=='建-三维-栏杆');rcs=[]
 for o in doc.Objects:
  if o.Attributes.LayerIndex!=li or not isinstance(o.Geometry,G.Curve):continue
  bb=o.Geometry.GetBoundingBox(True)
  if mi[0]<=bb.Center.X<=ma[0] and mi[1]<=bb.Center.Y<=ma[1]:rcs.append(o.Geometry)
 for c in G.Curve.JoinCurves(rcs,tol):
  segments=c.DuplicateSegments() if isinstance(c,(G.PolyCurve,G.PolylineCurve)) else [c]
  for cc in segments:
   cc=cc.DuplicateCurve();cc.Transform(G.Transform.Translation(-mi[0],-mi[1],z));bb=cc.GetBoundingBox(True)
   if bb.Min.X<-.01 or bb.Min.Y<-.01 or bb.Max.X>168200.01 or bb.Max.Y>118800.01:
    # Exact clipping via source-frame planar curve intersections.
    boundary=G.PolylineCurve([G.Point3d(0,0,z),G.Point3d(168200,0,z),G.Point3d(168200,118800,z),G.Point3d(0,118800,z),G.Point3d(0,0,z)])
    xs=G.Intersect.Intersection.CurveCurve(cc,boundary,tol,tol);ts=[x.ParameterA for x in xs if x.IsPoint];parts=cc.Split(ts) if ts else [cc]
    parts=[q for q in parts if -.01<=q.PointAtNormalizedLength(.5).X<=168200.01 and -.01<=q.PointAtNormalizedLength(.5).Y<=118800.01]
   else:parts=[cc]
   for q in parts:keep(G.Surface.CreateExtrusion(q,G.Vector3d(0,0,1200)).ToBrep(),'建-三维-栏杆','railing_plane')
# Slabs: use exact original planar curves including arcs and holes when source is closed.
slabitems=[i for i in src['items'] if i['role']=='slab'];exactfaces=[]
if slabitems and all(i['closed'] for i in slabitems):
 curves=[]
 for i in slabitems:
  obj=doc.Objects.FindId(System.Guid(i['source']));c=obj.Geometry.DuplicateCurve();j={'B1':0,'GF':1,'1F':17,'2F':16,'3F':15,'4F':14,'5F':13,'6F':3,'RF':2}[FLOOR];fr=json.load(open(root+'frames-texts.json'))['frames'][j];a=fr['bbox'][0];c.Transform(G.Transform.Translation(-a[0],-a[1],z));curves.append(c)
 exactfaces=list(G.Brep.CreatePlanarBreps(curves,tol) or [])
 if not exactfaces:raise Exception('Exact slab faces failed')
else:
 for poly in p['slabs']:exactfaces.extend(G.Brep.CreatePlanarBreps([cv(poly['outer'],z)]+[cv(r,z) for r in poly['holes']],tol) or [])
for f in exactfaces:
 meta={'Inferred':'True','InferenceBasis':p['slab_basis']} if p.get('slab_inferred') else {'ContourBasis':'Exact source closed curves' if all(i['closed'] for i in slabitems) else 'Source curves joined and polygonized'}
 for base,thick,role in [(0,-200,'slab_finish_200'),(-200,-100,'slab_structure_100')]:
  ff=f.DuplicateBrep();ff.Transform(G.Transform.Translation(0,0,base));keep(ff.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0,0,0),G.Point3d(0,0,thick)),True),'0-楼板线',role,True,meta)
def layer(name,parent):
 found=next((l for l in doc.Layers if not l.IsDeleted and l.ParentLayerId==parent and l.Name.casefold()==name.casefold()),None)
 if found:return found
 l=Rhino.DocObjects.Layer();l.Name=name;l.ParentLayerId=parent
 source=next((q for q in doc.Layers if dec(q.Name)==name and q.ParentLayerId==System.Guid.Empty),None)
 if source:l.Color=source.Color;l.LinetypeIndex=source.LinetypeIndex;l.PlotColor=source.PlotColor;l.PlotWeight=source.PlotWeight
 idx=doc.Layers.Add(l)
 if idx<0:raise Exception('Layer create failed '+name)
 return doc.Layers[idx]
parent=layer('AI建模',System.Guid.Empty);fl=layer(FLOOR,parent.Id);lids={};ids=[]
def attr(name,role,meta=None):
 if name not in lids:lids[name]=layer(name,fl.Id).Index
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=lids[name];a.Name=role
 for k,v in dict(AIRun=run,AIRole=role,AIFloor=FLOOR,FloorBase=str(z),FloorHeight=str(h),source_layer=name,**(meta or {})).items():a.SetUserString(k,str(v))
 return a
for b,l,role,solid,meta in pending:
 oid=doc.Objects.AddBrep(b,attr(l,role,meta))
 if oid==System.Guid.Empty:raise Exception('Add failed')
 ids.append(str(oid))
for a,b,bh,l,role in blockpending:
 width=a.DistanceTo(b);nom=round(width);name=('门' if role=='door_plane' else '窗')+'_W'+str(nom)+'_H'+str(int(round(bh)))
 idef=doc.InstanceDefinitions.Find(name)
 if idef is None:
  geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,bh)).ToBrep()
  da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent
  idx=doc.InstanceDefinitions.Add(name,'南方某小学 '+name+'; surface only; dimensions mm',G.Point3d.Origin,[geo],[da])
  if idx<0:raise Exception('Block add failed '+name)
  idef=doc.InstanceDefinitions[idx]
 u=b-a;u.Unitize();v=G.Vector3d(-u.Y,u.X,0);xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=v.X;xf.M11=v.Y;xf.M03=a.X;xf.M13=a.Y;xf.M23=a.Z
 at=attr(l,role,{'BlockName':name,'Width':width,'Height':bh});oid=doc.Objects.AddInstanceObject(idef.Index,xf,at)
 if oid==System.Guid.Empty:raise Exception('Instance add failed')
 ids.append(str(oid))
report={'floor':FLOOR,'created_ids':ids,'counts':dict(Counter([r for b,l,r,so,me in pending]+[r for a,b,bh,l,r in blockpending])),'warnings':warnings,'base':z,'height':h,'wall_height':p.get('wall_height'),'block_instances':len(blockpending),'solids':sum(so for b,l,r,so,me in pending)}
json.dump(report,open(root+FLOOR+'-build.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in report.items() if k not in ['created_ids','warnings']};result['warnings']=warnings;doc.Views.Redraw()
