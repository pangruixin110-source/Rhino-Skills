import Rhino,System,json,math,time
from System import Guid
from System.Drawing import Color
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-20261106');cfg=json.loads((out/'standard.json').read_text());run='south-railing-20261106';tol=doc.ModelAbsoluteTolerance
if any(o.Attributes.GetUserString('run_id')==run for o in doc.Objects):raise Exception('Existing run; reconcile before retry')
sourcecrc={str(o.Id):int(o.Geometry.DataCRC(0)) for o in doc.Objects}
f=Rhino.FileIO.File3dm.Read(str(out/'standard-surface.3dm'));base=list(f.Objects)[0].Geometry.DuplicateBrep()
path=doc.Objects.FindId(Guid(cfg['path_id'])).Geometry;ok,poly=path.TryGetPolyline();points=list(poly);points.reverse()
a=points[0];last=points[-1];ex=rg.Vector3d(last.X-a.X,last.Y-a.Y,0);ex.Unitize();ey=rg.Vector3d(-ex.Y,ex.X,0)
stations=[(p.X-a.X)*ex.X+(p.Y-a.Y)*ex.Y for p in points];L=stations[-1]
if max(abs((p.X-a.X)*ey.X+(p.Y-a.Y)*ey.Y) for p in points)>.001:raise Exception('Target XY is not straight')
def height(s):
 i=next((i for i in range(len(stations)-1) if s<=stations[i+1]+1e-7),len(stations)-2)
 return points[i].Z+(points[i+1].Z-points[i].Z)*(s-stations[i])/(stations[i+1]-stations[i])
def clip(b,lo,hi):
 for xx,normal in [(lo,rg.Vector3d(-1,0,0)),(hi,rg.Vector3d.XAxis)]:
  box=b.GetBoundingBox(True)
  if (normal.X<0 and box.Min.X>=xx-tol) or (normal.X>0 and box.Max.X<=xx+tol):continue
  parts=list(b.Trim(rg.Plane(rg.Point3d(xx,0,0),normal),tol))
  if len(parts)!=1:raise Exception('Clip failed '+str((xx,len(parts))))
  b=parts[0]
 return b
# Map local source x to path station, preserving XY width and vertical Z offsets.
def transform(offset,slope,zintercept):
 t=rg.Transform.Identity;t.M00=ex.X;t.M01=ey.X;t.M02=0;t.M03=a.X+ex.X*(offset-cfg['x0'])-ey.X*cfg['reference_y'];t.M10=ex.Y;t.M11=ey.Y;t.M12=0;t.M13=a.Y+ex.Y*(offset-cfg['x0'])-ey.Y*cfg['reference_y'];t.M20=slope;t.M21=0;t.M22=1;t.M23=zintercept+slope*(offset-cfg['x0'])-cfg['baseline_z'];return t
# Validate clipping convention before adding any geometry.
probe=clip(base.DuplicateBrep(),cfg['x0']+100,cfg['x0']+200)
pb=probe.GetBoundingBox(True)
if abs(pb.Min.X-(cfg['x0']+100))>.01 or abs(pb.Max.X-(cfg['x0']+200))>.01:raise Exception('Clip halfspace mismatch')
def layer(name,parent=None,color=Color.White,visible=True):
 full=name if parent is None else doc.Layers[parent].FullPath+'::'+name
 old=next((l.Index for l in doc.Layers if l.FullPath==full),None)
 if old is not None:return old
 l=Rhino.DocObjects.Layer();l.Name=name;l.Color=color
 if parent is not None:l.ParentLayerId=doc.Layers[parent].Id
 i=doc.Layers.Add(l)
 if i<0:raise Exception('Layer failed')
 if not visible:doc.Layers[i].IsVisible=False;doc.Layers[i].SetPersistentVisibility(False);doc.Layers[i].CommitChanges()
 return i
ai=layer('AI建模');rl=layer('栏杆',ai);pipeslayer=layer('竖向管-R5',rl);toplayer=layer('顶部扶手-R10',rl);ref=layer('ref');helper=layer('栏杆过程面',ref,Color.Gray,False)
ids=[];surfaceids=[];records=[];pipe_cache={};fail=[]
def add(g,li,role,meta):
 at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=li;at.Name=role;at.SetUserString('run_id',run);at.SetUserString('role',role);at.SetUserString('station_data',json.dumps(meta));id=doc.Objects.AddBrep(g,at)
 if id==Guid.Empty:raise Exception('Add failed')
 return str(id)
# Retain original joined standard and mapped, trimmed process surfaces, hidden by layer.
surfaceids.append(add(base,helper,'Loft-Sweep2-Join标准面',{}))
modules=int(math.ceil(L/4300));surfaceqa=[]
for m in range(modules):
 lo=m*4300;hi=min(L,lo+4300)
 for j in range(len(stations)-1):
  s0=max(lo,stations[j]);s1=min(hi,stations[j+1])
  if s1-s0<tol:continue
  b=clip(base.DuplicateBrep(),cfg['x0']+s0-lo,cfg['x0']+s1-lo);k=(points[j+1].Z-points[j].Z)/(stations[j+1]-stations[j]);zi=points[j].Z-k*stations[j];b.Transform(transform(lo,k,zi))
  if not b.IsValid:raise Exception('Mapped surface invalid')
  surfaceids.append(add(b,helper,'沿高差裁切开放面',{'module':m,'s0':s0,'s1':s1}));surfaceqa.append({'module':m,'s0':s0,'s1':s1,'faces':b.Faces.Count})
# Continuous 30mm contour grid throughout the whole run. Ends inset 5mm to fit full tube radius.
ss=[5.+30*i for i in range(int(math.floor((L-10)/30))+1)]
height_error=0.;station_error=0.
for n,s in enumerate(ss):
 m=int(s//4300);local=s-m*4300;key=round(local,5)
 if key not in pipe_cache:
  curves=list(rg.Brep.CreateContourCurves(base,rg.Plane(rg.Point3d(cfg['x0']+local,0,0),rg.Vector3d.XAxis)))
  curves=list(rg.Curve.JoinCurves(curves,tol))
  if len(curves)!=1:raise Exception('Contour not single '+str((s,len(curves))))
  cr=curves[0];ps=list(rg.Brep.CreatePipe(cr,5.,False,rg.PipeCapMode.Flat,True,tol,doc.ModelAngleToleranceRadians))
  if not ps or not all(b.IsValid and b.IsSolid for b in ps):raise Exception('Pipe failed '+str(s))
  pipe_cache[key]=(cr,ps)
 cr,ps=pipe_cache[key];t=transform(m*4300,0,height(s))
 p=cr.PointAtEnd if cr.PointAtEnd.Z<cr.PointAtStart.Z else cr.PointAtStart;pp=rg.Point3d(p);pp.Transform(t);height_error=max(height_error,abs(pp.Z-height(s)));station_error=max(station_error,abs((pp.X-a.X)*ex.X+(pp.Y-a.Y)*ex.Y-s))
 for b in ps:
  bb=b.DuplicateBrep();bb.Transform(t);ids.append(add(bb,pipeslayer,'Contour-Pipe-R5',{'station':s,'module':m,'radius':5}));records.append({'station':s,'radius':5})
 if n%200==0:(out/'progress.json').write_text(json.dumps({'done':n,'total':len(ss)}))
# Handrail follows the upper joined boundary, split at slope changes and clipped to run length.
tops=[doc.Objects.FindId(Guid(i)).Geometry.DuplicateCurve() for i in ['dd73fe9a-d077-400c-aff4-db7d87892006','5c9485b7-3515-433a-b392-d718847f7e4a','52305007-28ba-4e3e-8396-18876038b18a']]
for c in tops:
 if c.PointAtStart.X>c.PointAtEnd.X:c.Reverse()
for m in range(modules):
 lo=m*4300
 for c in tops:
  box=c.GetBoundingBox(True)
  for j in range(len(stations)-1):
   s0=max(lo+box.Min.X-cfg['x0'],stations[j],0);s1=min(lo+box.Max.X-cfg['x0'],stations[j+1],L)
   if s1-s0<tol:continue
   # Find exact x station parameters by bisection (longitudinal curves are monotone in X).
   def param(xx):
    aa=c.Domain.T0;bb=c.Domain.T1
    for _ in range(55):
     md=(aa+bb)/2
     if c.PointAt(md).X<xx:aa=md
     else:bb=md
    return (aa+bb)/2
   cc=c.Trim(param(cfg['x0']+s0-lo),param(cfg['x0']+s1-lo));k=(points[j+1].Z-points[j].Z)/(stations[j+1]-stations[j]);zi=points[j].Z-k*stations[j];cc.Transform(transform(lo,k,zi))
   ps=list(rg.Brep.CreatePipe(cc,10.,False,rg.PipeCapMode.Flat,True,tol,doc.ModelAngleToleranceRadians))
   for b in ps:
    # Trim full pipe at overall terminal planes; cap the cuts.
    for sval,normal in [(0,-ex),(L,ex)]:
     plane=rg.Plane(rg.Point3d(a.X+ex.X*sval,a.Y+ex.Y*sval,0),normal)
     corners=b.GetBoundingBox(True).GetCorners();ds=[plane.DistanceTo(p) for p in corners]
     if max(ds)>tol:
      parts=list(b.Trim(plane,tol))
      if len(parts)==1:b=parts[0].CapPlanarHoles(tol) or parts[0]
    if not b.IsValid or not b.IsSolid:raise Exception('Handrail invalid')
    ids.append(add(b,toplayer,'顶部扶手-Pipe-R10',{'s0':s0,'s1':s1,'radius':10}))
# Hide only original standard and contour examples for clean target review; keep target paths.
hidden=[]
for id in sourcecrc:
 o=doc.Objects.FindId(Guid(id))
 if str(o.Id)!=cfg['path_id'] and isinstance(o.Geometry,(rg.Curve,rg.Brep)):
  doc.Objects.Hide(o.Id,True);hidden.append(id)
new=[doc.Objects.FindId(Guid(i)) for i in ids]
if not all(o.Geometry.IsValid and o.Geometry.IsSolid for o in new):raise Exception('Final solids invalid')
unchanged=all(int(doc.Objects.FindId(Guid(i)).Geometry.DataCRC(0))==v for i,v in sourcecrc.items())
state={'ids':ids,'surface_ids':surfaceids,'source_crc':sourcecrc,'hidden_source_ids':hidden,'count':len(ids),'pipe_count':len(records),'handrail_count':len(ids)-len(records),'standard_length':4300,'contour_pitch':30,'pipe_radius':5,'handrail_radius':10,'target_plan_length':L,'target_3d_length':path.GetLength(),'target_stations':stations,'target_z':[p.Z for p in points],'modules':modules,'max_bottom_height_error':height_error,'max_station_error':station_error,'all_valid_solid':True,'source_crc_equal':unchanged,'surface_segments':surfaceqa,'run_id':run,'reference_y':cfg['reference_y'],'base_z':cfg['baseline_z']}
(out/'build-state.json').write_text(json.dumps(state,ensure_ascii=False,indent=2));doc.Views.Redraw();result={k:v for k,v in state.items() if k not in ['ids','surface_ids','source_crc','hidden_source_ids','surface_segments']}
