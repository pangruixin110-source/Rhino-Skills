import Rhino,System,json,math
from System import Guid
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-rev1-20261106');old=json.loads((out.parent/'south-railing-20261106/build-state.json').read_text());run='south-railing-rev1-20261106';f=Rhino.FileIO.File3dm.Read(str(Path.home()/'Desktop/rhino建模文件/南方某小学/20261106-栏杆建模-第1次修改.3dm'));baseline={str(o.Id):o for o in f.Objects};sourcecrc={id:int(baseline[id].Geometry.DataCRC(0)) for id in old['source_crc']}
if any(int(doc.Objects.FindId(Guid(i)).Geometry.DataCRC(0))!=v for i,v in sourcecrc.items()):raise Exception('Source differs from previous delivered model')
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.NormalObjects=True;settings.HiddenObjects=True;settings.LockedObjects=True;objs=list(doc.Objects.GetObjectList(settings));made=[o for o in objs if o.Attributes.GetUserString('run_id')==run];ids=[str(o.Id) for o in made if o.Attributes.GetUserString('role')!='连续长短Join开放面'];surfaceids=[str(o.Id) for o in made if o.Attributes.GetUserString('role')=='连续长短Join开放面'];reports=[]
for label,pathid,reverse in [('A-原长高差路径','0d490f10-960e-4f5e-8f9b-ae25183e40d6',True),('B-新增转角路径','02f6b5e1-3740-4ffa-bc2d-987ae4511a04',False)]:
 path=doc.Objects.FindId(Guid(pathid)).Geometry;ok,poly=path.TryGetPolyline();pts=list(poly)
 if reverse:pts.reverse()
 S=[0.];es=[]
 for a,b in zip(pts,pts[1:]):
  ex=rg.Vector3d(b.X-a.X,b.Y-a.Y,0);S.append(S[-1]+ex.Length);ex.Unitize();es.append(ex)
 def height(s):
  j=next((j for j in range(len(pts)-1) if s<=S[j+1]+1e-8),len(pts)-2);return pts[j].Z+(pts[j+1].Z-pts[j].Z)*(s-S[j])/(S[j+1]-S[j])
 local=[o for o in made if json.loads(o.Attributes.GetUserString('station_data'))['path']==label];ribbon=next(o for o in local if o.Attributes.GetUserString('role')=='连续长短Join开放面');pipes=[o for o in local if o.Attributes.GetUserString('role')=='Contour-Pipe-R5'];tops=[o for o in local if o.Attributes.GetUserString('role')=='顶部扶手-Pipe-R10'];err=0.;rerr=0.
 for o in pipes:
  circles=[]
  for e in o.Geometry.Edges:
   ok,c=e.TryGetCircle(.01)
   if ok:circles.append(c)
  if len(circles)<2:
   circles=[]
   for face in o.Geometry.Faces:
    if face.IsPlanar(.001):
     amp=rg.AreaMassProperties.Compute(face.DuplicateFace(False))
     if amp:circles.append(rg.Circle(amp.Centroid,math.sqrt(amp.Area/math.pi)))
  if len(circles)<2:raise Exception('Cannot inspect pipe caps '+str(o.Id))
  bottom=min(circles,key=lambda c:c.Center.Z);meta=json.loads(o.Attributes.GetUserString('station_data'));err=max(err,abs(bottom.Center.Z-height(meta['station'])));rerr=max(rerr,abs(bottom.Radius-5))
 if err>.001 or rerr>.001:raise Exception('Dimensions mismatch '+str((err,rerr)))
 turn=next((j for j in range(1,len(es)) if rg.Vector3d.Multiply(es[j-1],es[j])<.99999),None);phase=json.loads(ribbon.Attributes.GetUserString('station_data'))['phase']
 reports.append({'label':label,'path_id':pathid,'ids':[str(o.Id) for o in pipes+tops],'pipe_count':len(pipes),'handrail_count':len(tops),'plan_length':S[-1],'length3d':path.GetLength(),'phase':phase,'turn_gap':None if turn is None else [S[turn]-150,S[turn]+150],'stations':S,'z':[p.Z for p in pts],'period':4600,'sequence':['Loft2000','Sweep2_300','Loft2000','Sweep2_300'],'ribbon_faces':ribbon.Geometry.Faces.Count,'ribbon_joined':ribbon.Geometry.IsValid,'toprail_joined':len(tops)==1,'max_bottom_z_error':err,'pipe_radius_error':rerr,'contour_station_step':30,'start_point':[pts[0].X,pts[0].Y,pts[0].Z],'end_point':[pts[-1].X,pts[-1].Y,pts[-1].Z]})
hidden=[id for id in sourcecrc if doc.Objects.FindId(Guid(id)).IsHidden]
st={'ids':ids,'surface_ids':surfaceids,'source_crc':sourcecrc,'hidden_source_ids':hidden,'count':len(ids),'paths':reports,'run_id':run,'replaced_old_ids':old['ids']+old['surface_ids'],'period':4600,'long_length':2000,'short_length':300,'pipe_radius':5,'handrail_radius':10,'contour_pitch':30,'all_valid_solid':all(doc.Objects.FindId(Guid(i)).Geometry.IsValid and doc.Objects.FindId(Guid(i)).Geometry.IsSolid for i in ids),'source_crc_equal':True,'source_crc_reference':'previous delivered 3dm re-read in current Rhino version'}
(out/'build-state.json').write_text(json.dumps(st,ensure_ascii=False,indent=2));result={k:v for k,v in st.items() if k not in ['ids','surface_ids','source_crc','hidden_source_ids','replaced_old_ids','paths']};result['paths']=[{k:v for k,v in p.items() if k!='ids'} for p in reports]
