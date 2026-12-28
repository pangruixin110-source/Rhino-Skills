import Rhino,System,json,os
from System.Drawing import Color
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';P=json.load(open(R+'5f-native-plan.json'));f=Rhino.FileIO.File3dm.Read(R+'邮件原件-只读备份.3dm');parent=next(l for l in f.Layers if l.FullPath=='AI建模');l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();l.Name='建-楼梯';l.ParentLayerId=parent.Id;l.Color=Color.FromArgb(210,210,210);f.Layers.Add(l);li=next(x.Index for x in f.Layers if x.Id==l.Id);created=[];assemblies=[];cuts={'5F':[],'6F':[]};journal=[]
def B(x0,y0,x1,y1,z0,z1):return G.BoundingBox(G.Point3d(x0,y0,z0),G.Point3d(x1,y1,z1)).ToBrep()
def flight(start,direction,width,N,z,h):
 x,y=start;dx,dy=direction;wx,wy=width;pts=[G.Point3d(x,y,z)]
 for i in range(N):
  pts.append(G.Point3d(x+i*dx,y+i*dy,z+(i+1)*h))
  if i<N-1:pts.append(G.Point3d(x+(i+1)*dx,y+(i+1)*dy,z+(i+1)*h))
 length=((dx*dx+dy*dy)**.5);ex=dx/length;ey=dy/length;xx=x+(N-1)*dx+ex;yy=y+(N-1)*dy+ey;pts.extend([G.Point3d(xx,yy,z+N*h),G.Point3d(xx,yy,z+N*h-300),G.Point3d(x,y,z-300),pts[0]])
 surf=G.Surface.CreateExtrusion(G.PolylineCurve(pts),G.Vector3d(wx,wy,0));assert surf;g=surf.ToBrep().CapPlanarHoles(.01);assert g and g.IsValid and g.IsSolid
 if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 return g

def add(g,core,lo,hi,part,h):
 assert g.IsValid and g.IsSolid;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li;a.ObjectId=System.Guid.NewGuid();a.Name=core['key']+'-'+lo+'至'+hi+'-'+part
 for k,v in {'AIRun':'south-stairs-5f-20261118','AIRole':'stair_solid','AIFloor':lo,'StairUpperFloor':hi,'StairCore':core['key'],'StairRiser':str(h),'CAD5FGroup':str(core['cluster']),'SourceCADMailUID':'166'}.items():a.SetUserString(k,v)
 f.Objects.Add(g,a);created.append(str(a.ObjectId));return str(a.ObjectId)

for c in P['cores']:
 for lo,hi in ([('4F','5F'),('5F','6F')] if c['up6'] else [('4F','5F')]):
  z=P['floor_z'][lo];N=sum(c.get('counts',[])) if 'counts'in c else c['n1']+c['n2'];h=3600/N;s=c['step'];parts=[];typ=c['type'];bounds=None
  if typ=='U_vertical_north':
   n=c['n1'];parts=[flight((c['x0'],c['y0']),(0,s),(c['x1']-c['x0'],0),n,z,h),B(c['x0'],c['y1'],c['x3'],c['outer'],z+n*h-300,z+n*h),flight((c['x2'],c['y1']),(0,-s),(c['x3']-c['x2'],0),c['n2'],z+n*h,h)];bounds=(c['x0'],c['y0'],c['x3'],c['outer'])
  elif typ=='U_vertical_south':
   n=c['n1'];parts=[flight((c['x0'],c['y1']),(0,-s),(c['x1']-c['x0'],0),n,z,h),B(c['x0'],c['outer'],c['x3'],c['y2'],z+n*h-300,z+n*h),flight((c['x2'],c['y2']),(0,s),(c['x3']-c['x2'],0),c['n2'],z+n*h,h)];bounds=(c['x0'],c['outer'],c['x3'],c['y1'])
  elif typ=='U_horizontal_west':
   n=c['n1'];parts=[flight((c['x1'],c['y0']),(-s,0),(0,c['y1']-c['y0']),n,z,h),B(c['outer'],c['y0'],c['x0'],c['y3'],z+n*h-300,z+n*h),flight((c['x0'],c['y2']),(s,0),(0,c['y3']-c['y2']),c['n2'],z+n*h,h)];bounds=(c['outer'],c['y0'],c['x1'],c['y3'])
  elif typ=='U_horizontal_east':
   shift=74648.01572177513-c['x0'];n=c['n1'];parts=[flight((c['x0']+shift,c['y0']),(s,0),(0,c['y1']-c['y0']),n,z,h),B(c['x1']+shift,c['y0'],c['outer'],c['y3'],z+n*h-300,z+n*h),flight((c['x1'],c['y2']),(-s,0),(0,c['y3']-c['y2']),c['n2'],z+n*h,h)];bounds=(c['x0']+shift,c['y0'],c['outer'],c['y3'])
  else:
   x0,x1,x2,x3,x4,x5=[c['x'+str(i)] for i in range(6)];y0,y1,y2,y3,y4,y5=[c['y'+str(i)] for i in range(6)];ns=c['counts'];k=0
   specs=[((x2,y0),(s,0),(0,y1-y0),ns[0]),((x4,y2),(0,s),(x5-x4,0),ns[1]),((x3,y4),(-s,0),(0,y5-y4),ns[2]),((x0,y3),(0,-s),(x1-x0,0),ns[3])];lands=[(x3,y0,x5,y2),(x3,y3,x5,y5),(x0,y3,x2,y5)]
   for i,(start,d,w,n) in enumerate(specs):
    parts.append(flight(start,d,w,n,z+k*h,h));k+=n
    if i<3:parts.append(B(*lands[i],z+k*h-300,z+k*h))
   # The SW landing at upper floor remains part of the floor slab.
   cut1=B(x2,y0,x5,y5,-10000,30000);cut2=B(x0,y2,x2,y5,-10000,30000);cuts[hi].extend([(c['key'],cut1),(c['key'],cut2)])
  if bounds:cuts[hi].append((c['key'],B(*bounds,-10000,30000)))
  ids=[add(g,c,lo,hi,str(i+1),h) for i,g in enumerate(parts)];assemblies.append({'core':c['key'],'lo':lo,'hi':hi,'risers':N,'riser':h,'ids':ids,'part_count':len(parts)})
json.dump({'assemblies':assemblies,'created':created},open(R+'5f-build-stairs-progress.json','w'),ensure_ascii=False,indent=2)
# Modify only the affected native slab solids. Preserved faces retain native geometry through Boolean Difference.
for o in list(f.Objects):
 a=o.Attributes.Duplicate();fl=a.GetUserString('AIFloor');role=a.GetUserString('AIRole')
 if fl not in cuts or role not in ['slab_finish_200','slab_structure_100']:continue
 original=o.Geometry;bb=original.GetBoundingBox(True);parts=[original.DuplicateBrep()];operations=[]
 for key,cutter in cuts[fl]:
  cb=cutter.GetBoundingBox(True)
  if bb.Max.X<=cb.Min.X or bb.Min.X>=cb.Max.X or bb.Max.Y<=cb.Min.Y or bb.Min.Y>=cb.Max.Y:continue
  nextparts=[]
  for g in parts:
   if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
   before=G.VolumeMassProperties.Compute(g).Volume;res=G.Brep.CreateBooleanDifference(g,cutter,.01)
   if not res:
    corners=g.GetBoundingBox(True).GetCorners()
    if all(cutter.IsPointInside(p,.01,False) for p in corners):res=[]
    else:
     common=G.Brep.CreateBooleanIntersection(g,cutter,.01)
     if not common:res=[g]
     else:raise Exception('Slab difference failed with actual intersection '+fl+' '+key)
   assert all(b.IsValid and b.IsSolid for b in res);after=sum(G.VolumeMassProperties.Compute(b).Volume for b in res);assert after<=before+100
   if before-after>1:operations.append({'core':key,'volume_removed':before-after})
   nextparts.extend(res)
  parts=nextparts
 if not operations:continue
 sid=str(a.ObjectId);assert f.Objects.Delete(a.ObjectId)
 for i,g in enumerate(parts):
  aa=a.Duplicate()
  if i:aa.ObjectId=System.Guid.NewGuid()
  f.Objects.Add(g,aa)
 journal.append({'id':sid,'floor':fl,'role':role,'operations':operations,'result_ids':[str(a.ObjectId)]})
p=R+'20261118-5F楼梯及楼板开洞-第1次修改.3dm';assert not os.path.exists(p);assert f.Write(p,8)
report={'path':p,'assemblies':assemblies,'created_ids':created,'slab_changes':journal,'covered_5f_groups':[0,1,2,3,4],'local_drop_count':0,'no_local_reason':'all 5F groups match neighboring 4F or 6F frame; no single-floor-only stair','scope_complete':'5F','whole_project_complete':False};json.dump(report,open(R+'5f-build-report.json','w'),ensure_ascii=False,indent=2);result={'path':p,'stair_assemblies':len(assemblies),'new_solids':len(created),'modified_slabs':len(journal),'covered_5f_groups':[0,1,2,3,4]}
