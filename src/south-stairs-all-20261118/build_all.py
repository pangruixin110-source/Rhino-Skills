import Rhino,System,json,os,math
G=Rhino.Geometry;R='.//artifacts/south-stairs-all-20261118/';O='.//artifacts/south-stairs-20261118/';P=json.load(open(R+'all-plan-final.json'));old=json.load(open(O+'5f-build-report.json'));source=old['path'];f=Rhino.FileIO.File3dm.Read(source);li=next(l.Index for l in f.Layers if l.FullPath=='AI建模::建-楼梯');run='south-stairs-all-20261118';new=[];assemblies=[];cuts={};journal=[];drop_created=[]
def V(p,z=0):return G.Point3d(float(p[0]),float(p[1]),float(z))
def extrude(poly,z0,z1):
 loops=[]
 for ps in [poly['outer']]+poly.get('holes',[]):
  p=[V(x)for x in ps]
  if p[0].DistanceTo(p[-1])>.0001:p.append(p[0])
  loops.append(G.PolylineCurve(p))
 faces=G.Brep.CreatePlanarBreps(loops,.01);assert faces and len(faces)==1,'Planar region failed';path=G.LineCurve(G.Point3d(0,0,0),G.Point3d(0,0,z1-z0));b=faces[0].Faces[0].CreateExtrusion(path,True);assert b and b.IsValid and b.IsSolid;b.Transform(G.Transform.Translation(0,0,z0))
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 return b

def add(b,a,key,part,role='stair_solid'):
 assert b.IsValid and b.IsSolid
 at=Rhino.DocObjects.ObjectAttributes();at.ObjectId=System.Guid.NewGuid();at.LayerIndex=li;at.Name=key+'-'+str(part)
 for k,v in {'AIRun':run,'AIRole':role,'AIFloor':a['lo'],'StairUpperFloor':a.get('hi')or a['lo'],'StairCore':key,'StairRiser':str(a['riser']),'StairRiserCount':str(a['N']),'LocalStair':str(a.get('local',False)),'SourceCADMailUID':'166','SourceDrawingFloor':a.get('source_floor',a['lo']),'SourceDrawingGroup':str(a.get('source_group',''))}.items():at.SetUserString(k,v)
 f.Objects.Add(b,at);sid=str(at.ObjectId);new.append(sid);return sid

def flight(r,z,h):
 ux,uy=r['u'];nx,ny=r['n'];sg=r.get('sign',1);q=r['q0']if sg==1 else r['q1'];dq=(r['q1']-r['q0'])/(r['N']-1)*sg;x=ux*r['w0']+nx*q;y=uy*r['w0']+ny*q;dx=nx*dq;dy=ny*dq;N=r['N'];depth=max(300,h+100);p=[G.Point3d(x,y,z)]
 for i in range(N):
  p.append(G.Point3d(x+i*dx,y+i*dy,z+(i+1)*h))
  if i<N-1:p.append(G.Point3d(x+(i+1)*dx,y+(i+1)*dy,z+(i+1)*h))
 ex=nx*sg;ey=ny*sg;xx=x+(N-1)*dx+ex;yy=y+(N-1)*dy+ey;p.extend([G.Point3d(xx,yy,z+N*h),G.Point3d(xx,yy,z+N*h-depth),G.Point3d(x,y,z-depth),p[0]])
 s=G.Surface.CreateExtrusion(G.PolylineCurve(p),G.Vector3d(ux*(r['w1']-r['w0']),uy*(r['w1']-r['w0']),0));assert s;g=s.ToBrep().CapPlanarHoles(.01);assert g and g.IsValid and g.IsSolid
 if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 return g

for a in P['assemblies']:
 ids=[];k=0;h=a['riser'];z=a['z']
 if 'variable_rungs'in a:
  rows=a['variable_rungs'];u0=[rows[0][1][j]-rows[0][0][j]for j in [0,1]];L=math.hypot(*u0);u=[x/L for x in u0];n=[-u[1],u[0]]
  for i,row in enumerate(rows):
   nxt=rows[i+1]if i<len(rows)-1 else [[p[j]+n[j]for j in [0,1]]for p in row];ps=[row[0],row[1],nxt[1],nxt[0],row[0]];top=z+(i+1)*h;ids.append(add(extrude({'outer':ps},top-h-300,top),a,a['key'],len(ids)+1))
 else:
  for i,r in enumerate(a['runs']):
   try:g=flight(r,z+k*h,h)
   except Exception as e:raise Exception('Flight build '+a['key']+' run '+str(i)+' '+str(e))
   ids.append(add(g,a,a['key'],len(ids)+1));k+=r['N']
   for land in a['landings']:
    if land['after']==i:ids.append(add(extrude(land['polygon'],z+k*h-300,z+k*h),a,a['key'],len(ids)+1))
 if not a['local']:cuts.setdefault(a['hi'],[]).append({'key':a['key'],'polygon':a['hole'],'type':'opening'})
 assemblies.append({'key':a['key'],'lo':a['lo'],'hi':a['hi'],'N':a['N'],'riser':h,'z':z,'height':a['height'],'ids':ids,'local':a['local'],'source_floor':a['source_floor'],'source_group':a['source_group']})
json.dump({'assemblies':assemblies,'new_ids':new},open(R+'build-progress.json','w'),ensure_ascii=False,indent=2)
# Verified four-flight square-well component, copied as native Breps to the 3F->4F location.
look={str(o.Attributes.ObjectId):o for o in f.Objects};s=next(a for a in old['assemblies']if a['core']=='N02'and a['lo']=='4F');ids=[];a={'lo':'3F','hi':'4F','N':s['risers'],'riser':s['riser'],'local':False}
for sid in s['ids']:
 g=look[sid].Geometry.DuplicateBrep();g.Transform(G.Transform.Translation(0,0,-3600));ids.append(add(g,a,'3407-N02',len(ids)+1))
assemblies.append({'key':'3407-N02','lo':'3F','hi':'4F','N':22,'riser':3600/22,'z':8600,'height':3600,'ids':ids,'local':False,'source_floor':'3F','source_group':6})
x0=80747.834868;x2=82077.834868;x5=84447.834868;y0=98616.772920;y2=99916.772920;y5=102516.772920
for xlo,ylo,xhi,yhi in [(x2,y0,x5,y5),(x0,y2,x2,y5)]:cuts.setdefault('4F',[]).append({'key':'3407-N02','type':'opening','polygon':{'outer':[[xlo,ylo],[xhi,ylo],[xhi,yhi],[xlo,yhi],[xlo,ylo]],'holes':[]}})
# GF outdoor folded grand steps. Ramp lines are deliberately not counted as treads.
for a0 in P.get('contour_stairs',[]):
 a={'lo':a0['floor'],'hi':None,'N':a0['N'],'riser':150,'local':True};ids=[]
 for i,p in enumerate(a0['treads']):
  top=a0['z']+(i+1)*150;ids.append(add(extrude(p,top-450,top),a,a0['key'],i+1))
 assemblies.append({'key':a0['key'],'lo':'GF','hi':None,'N':9,'riser':150,'z':a0['z'],'height':1350,'ids':ids,'local':True,'source_floor':'GF','source_group':0})
for aa in P['assemblies']:
 if aa.get('local')and aa.get('drop_enabled'):
  cuts.setdefault(aa['lo'],[]).append({'key':aa['key']+'-under-stair','polygon':aa['hole'],'type':'drop','drop':aa['height']})
for d in P['drops']:cuts.setdefault(d['floor'],[]).append({'key':'+'.join(d['keys']),'polygon':d['polygon'],'type':'drop','drop':d['height']})
json.dump({'assemblies':assemblies,'new_ids':new},open(R+'build-progress.json','w'),ensure_ascii=False,indent=2)

def difference(g,cut):
 if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 res=G.Brep.CreateBooleanDifference(g,cut,.01)
 if res is None or len(res)==0:
  if all(cut.IsPointInside(p,.01,False)for p in g.GetBoundingBox(True).GetCorners()):return []
  inter=G.Brep.CreateBooleanIntersection(g,cut,.01)
  if not inter:return [g]
  raise Exception('Boolean Difference failed despite positive intersection')
 assert all(x.IsValid and x.IsSolid for x in res);return list(res)
cutsolids={fl:[(x,extrude(x['polygon'],-30000,50000))for x in ops]for fl,ops in cuts.items()}
for o in list(f.Objects):
 at=o.Attributes.Duplicate();fl=at.GetUserString('AIFloor');role=at.GetUserString('AIRole')
 if fl not in cuts or role not in ['slab_finish_200','slab_structure_100']:continue
 if at.GetUserString('AIRun')==run:continue
 original=o.Geometry;bb=original.GetBoundingBox(True);bodies=[original.DuplicateBrep()];ops=[];lowered=[]
 for op,cut in cutsolids[fl]:
  cb=cut.GetBoundingBox(True)
  if bb.Max.X<=cb.Min.X or bb.Min.X>=cb.Max.X or bb.Max.Y<=cb.Min.Y or bb.Min.Y>=cb.Max.Y:continue
  kept=[]
  for g in bodies:
   if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
   vol0=abs(G.VolumeMassProperties.Compute(g).Volume);res=difference(g,cut);vol1=sum(abs(G.VolumeMassProperties.Compute(x).Volume)for x in res);delta=vol0-vol1;assert delta>=-100
   if delta>1:
    ops.append({'key':op['key'],'type':op['type'],'removed_volume':delta})
    if op['type']=='drop':
     inside=G.Brep.CreateBooleanIntersection(g,cut,.01);assert inside and all(x.IsValid and x.IsSolid for x in inside);iv=sum(abs(G.VolumeMassProperties.Compute(x).Volume)for x in inside);assert abs(iv-delta)<max(100,delta*.00001),(iv,delta)
     for x in inside:x.Transform(G.Transform.Translation(0,0,-op['drop']));lowered.append((op,x))
   kept.extend(res)
  bodies=kept
 if not ops:continue
 sid=str(at.ObjectId);assert f.Objects.Delete(at.ObjectId);outids=[]
 for i,g in enumerate(bodies):
  aa=at.Duplicate()
  if i:aa.ObjectId=System.Guid.NewGuid()
  f.Objects.Add(g,aa);outids.append(str(aa.ObjectId))
 for op,g in lowered:
  aa=at.Duplicate();aa.ObjectId=System.Guid.NewGuid();aa.SetUserString('AIRun',run);aa.SetUserString('LocalDrop',str(op['drop']));aa.SetUserString('LocalDropStairs',op['key']);aa.SetUserString('OriginalSlabId',sid);f.Objects.Add(g,aa);drop_created.append(str(aa.ObjectId))
 journal.append({'original_id':sid,'floor':fl,'role':role,'operations':ops,'remaining_ids':outids,'lowered_count':len(lowered)})
 json.dump(journal,open(R+'slab-progress.json','w'),ensure_ascii=False,indent=2)
# Refine the already-created 5F flights from the actual up/down plan symbols.
phasechanges=[];pc=json.load(open(O+'5f-native-plan.json'));coretable={c['key']:c for c in pc['cores']};table={str(o.Attributes.ObjectId):o for o in f.Objects}
for asb in old['assemblies']:
 c=coretable[asb['core']];key=c['key'];parts=None
 if key in ['N01','NW01','S01']:
  t=G.Transform.Identity
  if key=='N01':t.M00=-1;t.M03=c['x0']+c['x3']
  else:t.M11=-1;t.M13=c['y0']+c['y3']
  parts=[]
  for sid in asb['ids']:
   g=table[sid].Geometry.DuplicateBrep();assert g.Transform(t)
   if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
   parts.append(g)
 elif key=='W01':
  zz=pc['floor_z'][asb['lo']];hh=3600/23
  right={'u':[1,0],'n':[0,1],'w0':c['x2'],'w1':c['x3'],'q0':c['y2'],'q1':c['y1'],'N':11,'sign':-1}
  left={'u':[1,0],'n':[0,1],'w0':c['x0'],'w1':c['x1'],'q0':c['y0'],'q1':c['y1'],'N':12,'sign':1}
  land={'outer':[[c['x0'],c['outer']],[c['x3'],c['outer']],[c['x3'],c['y2']],[c['x0'],c['y2']],[c['x0'],c['outer']]],'holes':[]}
  parts=[flight(right,zz,hh),extrude(land,zz+11*hh-300,zz+11*hh),flight(left,zz+11*hh,hh)]
 if parts is None:continue
 for sid,g in zip(asb['ids'],parts):
  assert g.IsValid and g.IsSolid;aa=table[sid].Attributes.Duplicate();aa.SetUserString('DirectionReview','20261118-upper-partial-flight-up');assert f.Objects.Delete(aa.ObjectId);f.Objects.Add(g,aa);phasechanges.append(sid)

path=R+'20261118-全楼楼梯开洞及局部降板-第2次修改.3dm';assert not os.path.exists(path);assert f.Write(path,8)
report={'path':path,'source':source,'new_stair_ids':new,'assemblies':assemblies,'slab_changes':journal,'lowered_slab_ids':drop_created,'modified_5f_stair_ids':phasechanges,'retained_5f_stairs':old['created_ids'],'exceptions':P['exceptions'],'frame_order':['B1','GF','1F','2F','3F','4F','5F','6F','RF']};json.dump(report,open(R+'build-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'new_assemblies':len(assemblies),'new_stair_solids':len(new),'slab_objects_changed':len(journal),'new_lowered_slab_parts':len(drop_created)}
