import Rhino,System,json,math
from System import Guid
from System.Drawing import Color
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-rev1-20261106');cfg=json.loads((out/'standard.json').read_text());run='south-railing-rev1-20261106';tol=.001
if any(o.Attributes.GetUserString('run_id')==run for o in doc.Objects):raise Exception('Run exists; reconcile')
oldstate=json.loads((out.parent/'south-railing-20261106/build-state.json').read_text());sourcecrc=oldstate['source_crc'];oldids=oldstate['ids']+oldstate['surface_ids']
if any(doc.Objects.FindId(Guid(i)) is None for i in sourcecrc):raise Exception('Source object missing')
f=Rhino.FileIO.File3dm.Read(str(out/'standard-surface.3dm'));base=list(f.Objects)[0].Geometry.DuplicateBrep();x0=cfg['x0'];P=4600.
def clip(b,lo,hi):
 for x,n in [(lo,-rg.Vector3d.XAxis),(hi,rg.Vector3d.XAxis)]:
  bb=b.GetBoundingBox(True)
  if n.X<0 and bb.Min.X>=x-tol or n.X>0 and bb.Max.X<=x+tol:continue
  ps=list(b.Trim(rg.Plane(rg.Point3d(x,0,0),n),tol))
  if len(ps)!=1:raise Exception('Clip failed')
  b=ps[0]
 return b
def layer(name,parent=None,visible=True):
 full=name if parent is None else doc.Layers[parent].FullPath+'::'+name
 li=next((l.Index for l in doc.Layers if l.FullPath==full),None)
 if li is not None:return li
 l=Rhino.DocObjects.Layer();l.Name=name;l.Color=Color.White
 if parent is not None:l.ParentLayerId=doc.Layers[parent].Id
 li=doc.Layers.Add(l)
 if li<0:raise Exception('Layer failed')
 if not visible:doc.Layers[li].IsVisible=False;doc.Layers[li].SetPersistentVisibility(False);doc.Layers[li].CommitChanges()
 return li
ai=layer('AI建模');root=layer('栏杆-第一轮修改',ai);ref=layer('ref');helper=layer('栏杆第一轮-过程面',ref,False)
ids=[];surfids=[];pathreports=[];allstations=[];hidden=[]
def add(b,li,role,meta):
 at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=li;at.Name=role;at.SetUserString('run_id',run);at.SetUserString('role',role);at.SetUserString('station_data',json.dumps(meta));id=doc.Objects.AddBrep(b,at)
 if id==Guid.Empty:raise Exception('Add failed')
 return str(id)
def contour(b,plane):
 cs=list(rg.Brep.CreateContourCurves(b,plane));cs=list(rg.Curve.JoinCurves(cs,tol))
 if len(cs)!=1:raise Exception('Contour count '+str(len(cs)))
 return cs[0]
def pipe(c,r):
 bs=list(rg.Brep.CreatePipe(c,r,False,rg.PipeCapMode.Flat,True,tol,doc.ModelAngleToleranceRadians))
 if not bs or not all(b.IsValid and b.IsSolid for b in bs):raise Exception('Pipe invalid')
 return bs
# Upper four curves: long-short-long-short, including new inter-module connector.
tops=[e.DuplicateCurve() for e in base.Edges if e.GetBoundingBox(True).Max.X-e.GetBoundingBox(True).Min.X>1 and e.GetBoundingBox(True).Min.Z>-300]
if len(tops)!=4:raise Exception('Upper sequence count '+str(len(tops)))
for c in tops:
 if c.PointAtStart.X>c.PointAtEnd.X:c.Reverse()
for label,pathid,reverse in [('A-原长高差路径','0d490f10-960e-4f5e-8f9b-ae25183e40d6',True),('B-新增转角路径','02f6b5e1-3740-4ffa-bc2d-987ae4511a04',False)]:
 path=doc.Objects.FindId(Guid(pathid)).Geometry;ok,poly=path.TryGetPolyline();pts=list(poly)
 if reverse:pts.reverse()
 segs=[];S=[0.]
 for a,b in zip(pts,pts[1:]):
  ex=rg.Vector3d(b.X-a.X,b.Y-a.Y,0);ll=ex.Length;ex.Unitize();ey=rg.Vector3d(-ex.Y,ex.X,0);segs.append((a,ex,ey,ll,(b.Z-a.Z)/ll));S.append(S[-1]+ll)
 L=S[-1];turn=next((j for j in range(1,len(segs)) if rg.Vector3d.Multiply(segs[j-1][1],segs[j][1])<.99999),None)
 phase=0. if turn is None else (2150.-S[turn])%2300.
 gap=None if turn is None else (S[turn]-150,S[turn]+150)
 def index(s):return next((j for j in range(len(segs)) if s<=S[j+1]+1e-8),len(segs)-1)
 def height(s):
  j=index(s);return pts[j].Z+segs[j][4]*(s-S[j])
 def matrix(offset,j,shear=True):
  a,ex,ey,ll,k=segs[j];k=k if shear else 0.;inter=pts[j].Z-segs[j][4]*S[j] if shear else 0
  t=rg.Transform.Identity;t.M00=ex.X;t.M01=ey.X;t.M03=a.X+ex.X*(offset-x0-S[j])-ey.X*cfg['reference_y'];t.M10=ex.Y;t.M11=ey.Y;t.M13=a.Y+ex.Y*(offset-x0-S[j])-ey.Y*cfg['reference_y'];t.M20=k;t.M23=inter+k*(offset-x0)-cfg['baseline_z'];return t
 li=layer(label,root);pipeli=layer('竖向管-R5',li);topli=layer('顶部扶手-R10',li)
 surfacepieces=[];gaptop=[];corner=None;cornerdata=None
 # Mapped long/short ribbon, excluding the corner connector to rebuild from real neighboring edges.
 for m in range(int(math.floor(phase/P))-1,int(math.ceil((L+phase)/P))+1):
  offset=m*P-phase
  for j in range(len(segs)):
   lo=max(offset,S[j],0.);hi=min(offset+P,S[j+1],L)
   ranges=[(lo,hi)]
   if gap:
    ranges=[]
    if lo<min(hi,gap[0]):ranges.append((lo,min(hi,gap[0])))
    if max(lo,gap[1])<hi:ranges.append((max(lo,gap[1]),hi))
   for s0,s1 in ranges:
    if s1-s0<tol:continue
    b=clip(base.DuplicateBrep(),x0+s0-offset,x0+s1-offset);b.Transform(matrix(offset,j));surfacepieces.append(b)
 # At XY turn, Sweep2 the two actual short edge profiles, then apply the piecewise Z field.
 if gap:
  rails=[]
  for s,j in [(gap[0],turn-1),(gap[1],turn)]:
   m=int(math.floor((s+phase)/P));offset=m*P-phase;local=s-offset;c=contour(base,rg.Plane(rg.Point3d(x0+local,0,0),rg.Vector3d.XAxis));c.Transform(matrix(offset,j))
   if c.PointAtStart.Z>c.PointAtEnd.Z:c.Reverse()
   rails.append(c)
  # Additional rail at the original corner lets each straight Sweep2 section follow its own slope.
  midpoints=[]
  exmid=segs[turn-1][1]+segs[turn][1];exmid.Unitize();eymid=rg.Vector3d(-exmid.Y,exmid.X,0)
  anchors=[]
  for s,j in [(gap[0],turn-1),(gap[1],turn)]:
   aa,ex,ey,ll,k=segs[j];anchors.append(rg.Point3d(aa.X+ex.X*(s-S[j]),aa.Y+ex.Y*(s-S[j]),height(s)))
  pa=pts[turn]
  for n in range(61):
   p0=rails[0].PointAtNormalizedLength(n/60.);p1=rails[1].PointAtNormalizedLength(n/60.)
   y0=rg.Vector3d.Multiply(p0-anchors[0],segs[turn-1][2]);y1=rg.Vector3d.Multiply(p1-anchors[1],segs[turn][2]);yy=(y0+y1)/2;zz=((p0.Z-height(gap[0]))+(p1.Z-height(gap[1])))/2
   midpoints.append(rg.Point3d(pa.X+eymid.X*yy,pa.Y+eymid.Y*yy,pa.Z+zz))
  middle=rg.Curve.CreateInterpolatedCurve(midpoints,3)
  sw=rg.SweepTwoRail();sw.SweepTolerance=tol;sw.AngleToleranceRadians=doc.ModelAngleToleranceRadians
  cornerparts=[];cornerdata=[]
  for ra,rb,sa,sb,na,nb in [(rails[0],middle,gap[0],S[turn],segs[turn-1][1],exmid),(middle,rails[1],S[turn],gap[1],exmid,segs[turn][1])]:
   bs=list(sw.PerformSweep(ra,rb,[rg.LineCurve(ra.PointAtStart,rb.PointAtStart),rg.LineCurve(ra.PointAtEnd,rb.PointAtEnd)]))
   if len(bs)!=1:raise Exception('Corner Sweep2 failed')
   b=bs[0];cornerparts.append(b);q=ra.PointAtStart;end=rb.PointAtStart;ch=rg.Vector3d(end.X-q.X,end.Y-q.Y,0);cl=ch.Length;ch.Unitize();cornerdata.append((sa,sb,q,ch,cl,b,na,nb))
   gaptop.append(rg.LineCurve(ra.PointAtEnd,rb.PointAtEnd))
  joined=list(rg.Brep.JoinBreps(cornerparts,tol))
  if len(joined)!=1:raise Exception('Corner join failed')
  corner=joined[0];surfacepieces.append(corner)
 # Full path Join is a required topological check, including all inter-module connectors.
 joined=list(rg.Brep.JoinBreps(surfacepieces,.003))
 if len(joined)!=1 or not joined[0].IsValid:raise Exception('Path ribbon not joined '+label+' '+str(len(joined)))
 ribbon=joined[0];surfids.append(add(ribbon,helper,'连续长短Join开放面',{'path':label,'phase':phase,'period':P}))
 cache={};local_ids=[];bottomerr=0.;npipe=0;stations=[5.+30*i for i in range(int(math.floor((L-10)/30))+1)]
 for n,s in enumerate(stations):
  if gap and gap[0]+tol<s<gap[1]-tol:
   sa,sb,q,ch,cl,part,na,nb=cornerdata[0] if s<=S[turn] else cornerdata[1];tt=(s-sa)/(sb-sa);u=tt*cl;nn=na*(1-tt)+nb*tt;nn.Unitize();c=contour(part,rg.Plane(rg.Point3d(q.X+ch.X*u,q.Y+ch.Y*u,0),nn));bs=pipe(c,5.);lower=min(c.PointAtStart.Z,c.PointAtEnd.Z);bottomerr=max(bottomerr,abs(lower-height(s)))
  else:
   m=int(math.floor((s+phase)/P));offset=m*P-phase;local=s-offset;key=round(local,6)
   if key not in cache:
    c=contour(base,rg.Plane(rg.Point3d(x0+local,0,0),rg.Vector3d.XAxis));cache[key]=(c,pipe(c,5.))
   c,proto=cache[key];j=index(s);t=matrix(offset,j,False);t.M23=height(s)-cfg['baseline_z'];bs=[]
   lower=rg.Point3d(c.PointAtStart if c.PointAtStart.Z<c.PointAtEnd.Z else c.PointAtEnd);lower.Transform(t);bottomerr=max(bottomerr,abs(lower.Z-height(s)))
   for b in proto:bb=b.DuplicateBrep();bb.Transform(t);bs.append(bb)
  for b in bs:local_ids.append(add(b,pipeli,'Contour-Pipe-R5',{'path':label,'station':s,'radius':5}));npipe+=1
  if n%300==0:(out/'progress.json').write_text(json.dumps({'path':label,'done':n,'total':len(stations)}))
 # Upper rail curves are transformed with same piecewise height field; connector across turn is real Sweep2 boundary.
 topcurves=[]
 for m in range(-1,int(math.ceil((L+phase)/P))+1):
  offset=m*P-phase
  for c in tops:
   bb=c.GetBoundingBox(True)
   for j in range(len(segs)):
    lo=max(offset+bb.Min.X-x0,S[j],0.);hi=min(offset+bb.Max.X-x0,S[j+1],L)
    ranges=[(lo,hi)] if not gap else [(lo,min(hi,gap[0])),(max(lo,gap[1]),hi)]
    for sa,sb in ranges:
     if sb-sa<tol:continue
     def param(x):
      aa=c.Domain.T0;zz=c.Domain.T1
      for _ in range(50):
       md=(aa+zz)/2
       if c.PointAt(md).X<x:aa=md
       else:zz=md
      return (aa+zz)/2
     cc=c.Trim(param(x0+sa-offset),param(x0+sb-offset));cc.Transform(matrix(offset,j));topcurves.append(cc)
 topcurves+=gaptop
 # Make a continuous handrail path before Pipe, minimizing internal caps and verifying no missing short segment.
 topjoined=list(rg.Curve.JoinCurves(topcurves,.01))
 if len(topjoined)!=1:raise Exception('Handrail sequence disconnected '+label+' '+str(len(topjoined)))
 topbs=pipe(topjoined[0],10.)
 for b in topbs:
  for s,j,normalsign in [(0.,0,-1),(L,len(segs)-1,1)]:
   a,ex,ey,ll,k=segs[j];pp=rg.Point3d(a.X+ex.X*(s-S[j]),a.Y+ex.Y*(s-S[j]),0);plane=rg.Plane(pp,ex*normalsign);ps=list(b.Trim(plane,tol))
   if len(ps)==1:b=ps[0].CapPlanarHoles(tol) or ps[0]
  if not b.IsValid or not b.IsSolid:raise Exception('End handrail cap invalid')
  local_ids.append(add(b,topli,'顶部扶手-Pipe-R10',{'path':label,'radius':10}))
 ids+=local_ids
 if bottomerr>.001:raise Exception('Height mismatch '+str(bottomerr))
 pathreports.append({'label':label,'path_id':pathid,'ids':local_ids,'pipe_count':npipe,'handrail_count':len(local_ids)-npipe,'plan_length':L,'length3d':path.GetLength(),'phase':phase,'turn_gap':gap,'stations':S,'z':[p.Z for p in pts],'period':P,'sequence':cfg['sequence'],'ribbon_faces':ribbon.Faces.Count,'ribbon_joined':True,'toprail_joined':True,'max_bottom_z_error':bottomerr,'contour_station_step':30,'start_point':[pts[0].X,pts[0].Y,pts[0].Z],'end_point':[pts[-1].X,pts[-1].Y,pts[-1].Z]})
# Retain baseline files; replace only known prior generated GUIDs in this working revision.
for id in oldids:
 o=doc.Objects.FindId(Guid(id))
 if o is not None:
  if o.Attributes.GetUserString('run_id')!='south-railing-20261106':raise Exception('Old object ownership mismatch')
  doc.Objects.Delete(o,True)
for id in sourcecrc:
 o=doc.Objects.FindId(Guid(id))
 if str(o.Id) not in [p['path_id'] for p in pathreports] and not o.IsHidden:doc.Objects.Hide(o.Id,True);hidden.append(id)
if not all(int(doc.Objects.FindId(Guid(i)).Geometry.DataCRC(0))==v for i,v in sourcecrc.items()):raise Exception('Source changed')
st={'ids':ids,'surface_ids':surfids,'source_crc':sourcecrc,'hidden_source_ids':hidden,'count':len(ids),'paths':pathreports,'run_id':run,'replaced_old_ids':oldids,'period':4600,'long_length':2000,'short_length':300,'pipe_radius':5,'handrail_radius':10,'contour_pitch':30,'all_valid_solid':all(doc.Objects.FindId(Guid(i)).Geometry.IsValid and doc.Objects.FindId(Guid(i)).Geometry.IsSolid for i in ids),'source_crc_equal':True}
(out/'build-state.json').write_text(json.dumps(st,ensure_ascii=False,indent=2));doc.Views.Redraw();result={k:v for k,v in st.items() if k not in ['ids','surface_ids','source_crc','hidden_source_ids','replaced_old_ids','paths']};result['paths']=[{k:v for k,v in p.items() if k!='ids'} for p in pathreports]
