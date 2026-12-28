import Rhino,System,json,os,importlib.util
from System.Drawing import Color
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';P=json.load(open(R+'wall-plan.json'));OX,OY=P['model_origin'];f=Rhino.FileIO.File3dm.Read(R+'base.3dm');out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;out.Settings.ModelAbsoluteTolerance=.01;l=Rhino.DocObjects.Layer();l.Name='new-dorm';out.Layers.Add(l);records=[];stairs=[]
p='/.codex/skills/rhino-operation/scripts/wall_shells.py';sp=importlib.util.spec_from_file_location('shells',p);mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
def add(g,fl,role,meta={}):
 assert g.IsValid and g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True)or[]);a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.ObjectId=System.Guid.NewGuid();a.WireDensity=-1;a.Name=fl+'-宿舍-'+role
 for k,v in {'AIRun':'south-dorm-20261123','AIRole':role,'AIFloor':fl,'BuildingZone':'Dormitory','MailUID':'173','SourceCADSHA256':'56671d61167dc5518c38d2c35cced3583b5ea4bc598f9cc13e6ab09f095958b3',**meta}.items():a.SetUserString(k,str(v))
 out.Objects.AddBrep(g,a);records.append({'id':str(a.ObjectId),'floor':fl,'role':role,**meta});return str(a.ObjectId)
def ext(ps,z0,z1):
 c=G.PolylineCurve([G.Point3d(x+OX,y+OY,z0)for x,y in ps]);bs=G.Brep.CreatePlanarBreps(c,.01);assert bs and len(bs)==1;b=bs[0].Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,z1-z0)),True)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 return b

def flight(x,y,dx,dy,N,widthvec,z0,h):
 ps=[G.Point3d(x+OX,y+OY,z0)]
 for i in range(N):
  ps.append(G.Point3d(x+OX+i*dx,y+OY+i*dy,z0+(i+1)*h))
  if i<N-1:ps.append(G.Point3d(x+OX+(i+1)*dx,y+OY+(i+1)*dy,z0+(i+1)*h))
 L=(dx*dx+dy*dy)**.5;ex=dx/L;ey=dy/L;xx=x+OX+(N-1)*dx+ex;yy=y+OY+(N-1)*dy+ey;ps.extend([G.Point3d(xx,yy,z0+N*h),G.Point3d(xx,yy,z0+N*h-300),G.Point3d(x+OX,y+OY,z0-300),ps[0]]);cv=G.PolylineCurve(ps);v=G.Vector3d(*widthvec);faces=[G.Surface.CreateExtrusion(s,v).ToBrep()for s in cv.DuplicateSegments()];caps=G.Brep.CreatePlanarBreps(cv,.01);assert caps and len(caps)==1;faces.append(caps[0]);end=caps[0].DuplicateBrep();end.Transform(G.Transform.Translation(v));faces.append(end);bs=G.Brep.JoinBreps(faces,.01);assert bs and len(bs)==1;b=bs[0];b.MergeCoplanarFaces(.01)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 assert all(ff.IsPlanar(.01)for ff in b.Faces);return b
for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:
 for i,c in enumerate(P['components']):
  for b in mod.build_wall_shell_with_staged_fallback(c,(OX,OY),.01):
   b.Transform(G.Transform.Translation(0,0,z));add(b,fl,'wall_solid',{'WallComponent':i,'FloorBase':z,'FloorHeight':3600,'DoorOpeningHeight':2200,'WindowSill':1200,'WindowHeight':1200})
 h=3600/22;hi={'3F':'4F','4F':'5F','5F':'6F','6F':'RF'}[fl]
 for core in ['DORM-W','DORM-E']:
  meta={'StairCore':core,'StairUpperFloor':hi,'StairRiserCount':22,'StairRiser':h,'FloorBase':z,'FloorHeight':3600,'LocalStair':False,'Method':'closed-profile-extrusion-planar-caps','Thickness':300};ids=[]
  if core=='DORM-W':
   runs=[(1600,10800,260,0,4,(0,1340,0),0),(2560,12200,0,260,7,(1340,0,0),4),(2380,13700,-260,0,4,(0,1400,0),11),(200,13760,0,-260,7,(1340,0,0),15)];lands=[(2380,10800,3900,12200,4),(2380,13760,3900,15100,11),(200,13760,1600,15100,15)]
  else:runs=[(17300,11100,0,270,11,(1240,0,0),0),(18760,13800,0,-270,11,(1240,0,0),11)];lands=[(17300,13800,20000,15100,11)]
  for a in runs:
   x,y,dx,dy,n,w,k=a;ids.append(add(flight(x,y,dx,dy,n,w,z+k*h,h),fl,'stair_solid',{**meta,'Part':'flight','RunRisers':n,'StartZ':z+k*h,'EndZ':z+(k+n)*h}))
  for x0,y0,x1,y1,k in lands:ids.append(add(ext([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],z+k*h-300,z+k*h),fl,'stair_solid',{**meta,'Part':'landing','LandingZ':z+k*h}))
  stairs.append({'floor':fl,'upper':hi,'core':core,'risers':22,'riser_mm':h,'ids':ids,'base_z':z,'top_z':z+3600})
 json.dump({'records':records,'stairs':stairs},open(R+'parts-progress.json','w'),ensure_ascii=False,indent=2)
path=R+'宿舍重建-墙及楼梯.3dm';assert not os.path.exists(path);assert out.Write(path,8);json.dump({'path':path,'records':records,'stairs':stairs},open(R+'parts-report.json','w'),ensure_ascii=False,indent=2);result={'parts':len(records),'walls':sum(r['role']=='wall_solid'for r in records),'stair_assemblies':len(stairs),'stair_solids':sum(len(s['ids'])for s in stairs)}
