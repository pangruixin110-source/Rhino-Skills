import Rhino,System,clr,json,importlib.util
from pathlib import Path
from Stairs.Core import StairOptions,StairGeometry,TreadDepthMode,StairStructure,RailSide,ExtraCurve
G=Rhino.Geometry;W=Path('.//artifacts/south-landscape-stairs-20261126');J=json.loads((W/'grand-surfaces.json').read_text());tested=[];mothers=Rhino.FileIO.File3dm()
# Run the installed StairsGen geometry engine; its actual levels drive the CAD-clipped surface rebuild.
for name,base,n,step,depth,width in [('small-seat',6016,15,152,300,1800),('small-stage',5560,3,152,300,1800),('lower',4800,5,152,300,7000),('large-seat',5712,5,456,900,20000),('entry',8296,1,152,300,20000)]:
 o=StairOptions();o.Curve=G.LineCurve(G.Point3d(0,0,base),G.Point3d(n*depth,0,base));o.TotalHeight=n*step;o.DesiredStepHeight=step;o.Width=width;o.DepthMode=TreadDepthMode.FitToCurve;o.MinAverageDepth=0;o.RestInterval=0;o.ShowNumbers=False;o.Railing=System.Enum.ToObject(clr.GetClrType(RailSide),0);o.AbsoluteTolerance=.001;o.SlabThickness=120
 r=StairGeometry.Build(o);levels=[s.TopZ for s in r.Layout.Steps];assert len(levels)==n,(name,levels);assert all(b.IsValid and b.IsSolid for b in r.Steps);tested.append({'run':name,'count':len(levels),'levels':levels,'warnings':list(r.Warnings),'mother_solids':len(r.Steps),'mother_faces':sum(b.Faces.Count for b in r.Steps)})
 for b in r.Steps:mothers.Objects.AddBrep(b,Rhino.DocObjects.ObjectAttributes())
allowed={5712};allowed.update(z for r in tested for z in r['levels']);assert all(c.get('z')is None or any(abs(c['z']-z)<.01 for z in allowed)for c in J['faces'])
B=J['basis'];O=B['O'];U=B['U'];V=B['V']
def world(p):return G.Point3d(O[0]+U[0]*p[0]+V[0]*p[1],O[1]+U[1]*p[0]+V[1]*p[1],p[2])
faces=[]
for i,row in enumerate(J['faces']):
 ps=[world(p)for p in row['outer']];curve=G.PolylineCurve(ps);bs=G.Brep.CreatePlanarBreps(curve,.001);assert bs and len(bs)==1,(i,'cap');b=bs[0]
 if row['holes']:
  for h in row['holes']:assert b.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[G.PolylineCurve([world(p)for p in h])])is not None
 assert b.IsValid,(i,'invalid');faces.append(b)
expected=sum(G.AreaMassProperties.Compute(b,True,False,False,False).Area for b in faces);joined=list(G.Brep.JoinBreps(faces,.01)or[]);assert joined
for b in joined:
 b.MergeCoplanarFaces(.001,.001);assert b.IsValid;assert not b.IsSolid,'landscape upper stair must have open underside'
area=sum(G.AreaMassProperties.Compute(b,True,False,False,False).Area for b in joined);assert abs(area-expected)<max(.01,expected*1e-7),(area,expected)
f=Rhino.FileIO.File3dm();f.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;f.Settings.ModelAbsoluteTolerance=.01
for i,b in enumerate(joined):
 a=Rhino.DocObjects.ObjectAttributes();a.ObjectId=System.Guid.NewGuid();a.Name='景观-3F至2F-踏面踢面-'+str(i+1);a.WireDensity=-1
 for k,v in {'AIRun':'south-landscape-20261126-mail175','AIRole':'landscape_stair_surface','AIFloor':'3F','StairCore':'landscape-grand','StairType':'landscape','SourceCADMailUID':175,'Generation':'StairsGen1.4.0 native Build; CAD-clipped treads/risers; no soffit or outer side caps','LowerElevation':4800,'UpperElevation':8600,'StageElevation':5712,'RiserHeight':152,'BigRiserHeight':456}.items():a.SetUserString(k,str(v))
 f.Objects.AddBrep(b,a)
assert f.Write(str(W/'grand-open-parts.3dm'),8);assert mothers.Write(str(W/'stairsgen-mothers-diagnostic.3dm'),8)
r={'passed':True,'actual_rhino':str(Rhino.RhinoApp.Version),'plugin':'StairsPlugin1.4.0','native_runs':tested,'surface_objects':len(joined),'faces':sum(b.Faces.Count for b in joined),'closed_solids':sum(b.IsSolid for b in joined),'area_before':expected,'area_after':area,'alignment':J['alignment']};(W/'grand-build-report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False))
