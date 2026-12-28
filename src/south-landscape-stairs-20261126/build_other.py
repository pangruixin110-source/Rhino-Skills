import Rhino,System,clr,json,importlib.util
from pathlib import Path
from Stairs.Core import StairOptions,StairGeometry,TreadDepthMode,RestStep
G=Rhino.Geometry;W=Path('.//artifacts/south-landscape-stairs-20261126');J=json.loads((W/'other-surfaces.json').read_text());P=json.loads((W/'other-stair-plans.json').read_text());s=importlib.util.spec_from_file_location('kernel','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');K=importlib.util.module_from_spec(s);s.loader.exec_module(K);F=Rhino.FileIO.File3dm();F.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;F.Settings.ModelAbsoluteTolerance=.01;report={}
for fl in ['1F','2F']:
 row=J[fl];o=StairOptions();o.Curve=G.LineCurve(G.Point3d(0,0,0),G.Point3d(3000 if fl=='1F'else 10510,0,0));o.TotalHeight=row['upper'];o.DesiredStepHeight=150;o.Width=4501.876 if fl=='1F'else 7000;o.DepthMode=TreadDepthMode.Custom;o.DepthOverride=300 if fl=='1F'else 270;o.MinAverageDepth=0;o.RestInterval=0;o.ShowNumbers=False;o.AbsoluteTolerance=.001;o.SlabThickness=120
 if fl=='2F':o.RestSteps.Add(RestStep(17,1600))
 native=StairGeometry.Build(o);levels=[x.TopZ for x in native.Layout.Steps];assert len(levels)==row['count']and all(abs((i+1)*150-z)<.01 for i,z in enumerate(levels));assert all(b.IsValid and b.IsSolid for b in native.Steps)
 if fl=='1F':
  p=P[fl];xs=sorted({xy[0]for c in row['cells']for xy in c['polygon']});y=p['lower_nosing_y'];ps=[G.Point3d(xs[0],y,0)]
  for i,z in enumerate(levels):ps.extend([G.Point3d(xs[0],y-i*300,z),G.Point3d(xs[0],y-(i+1)*300,z)])
  ps.extend([G.Point3d(xs[0],y-3000,0),ps[0]]);b,qa=K.extrude_profile(G.PolylineCurve(ps),G.Vector3d(xs[-1]-xs[0],0,0),.001);out=[b];assert b.IsSolid
 else:
  faces=[]
  for fi,r in enumerate(row['faces']):
   bs=G.Brep.CreatePlanarBreps(G.PolylineCurve([G.Point3d(*p)for p in r['outer']]),.001);assert bs and len(bs)==1,(fi,r);faces.append(bs[0])
  area=sum(G.AreaMassProperties.Compute(b,True,False,False,False).Area for b in faces);out=list(G.Brep.JoinBreps(faces,.01)or[]);assert out
  for b in out:b.MergeCoplanarFaces(.001,.001);assert b.IsValid and not b.IsSolid
  after=sum(G.AreaMassProperties.Compute(b,True,False,False,False).Area for b in out);assert abs(after-area)<max(.01,area*1e-6);qa={'area':area,'after':after,'closed_solids':sum(b.IsSolid for b in out)}
 for i,b in enumerate(out):
  a=Rhino.DocObjects.ObjectAttributes();a.ObjectId=System.Guid.NewGuid();a.Name='景观-'+fl+'-花园台阶-'+str(i+1);a.WireDensity=-1
  for k,v in {'AIRun':'south-landscape-20261126-mail175','AIRole':'landscape_stair_solid'if fl=='1F'else'landscape_stair_surface','AIFloor':fl,'StairCore':'landscape-'+fl,'StairType':'landscape','SourceCADMailUID':175,'Generation':'StairsGen1.4.0 native Build; CAD shape; filled base 1F / open treads and risers 2F','LowerElevation':0,'UpperElevation':row['upper'],'RiserHeight':150,'RiserCount':row['count'],'HeightBasis':'local garden stair count x150; independent of storey height'}.items():a.SetUserString(k,str(v))
  F.Objects.AddBrep(b,a)
 report[fl]={'native_steps':len(levels),'native_warnings':list(native.Warnings),'native_solids':len(native.Steps),'actual_riser':native.Layout.RiserHeight,'lower':0,'upper':row['upper'],'output_count':len(out),'qa':qa}
assert F.Write(str(W/'other-stair-parts.3dm'),8);(W/'other-build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
