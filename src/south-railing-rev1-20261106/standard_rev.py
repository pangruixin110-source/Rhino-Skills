import Rhino,System,json
from pathlib import Path
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-rev1-20261106');old=out.parent/'south-railing-20261106';cfg=json.loads((out/'standard.json').read_text());f=Rhino.FileIO.File3dm.Read(str(old/'standard-surface.3dm'));base=list(f.Objects)[0].Geometry.DuplicateBrep();x0=cfg['x0']
def edge(x):return next(e.DuplicateCurve() for e in base.Edges if abs(e.GetBoundingBox(True).Min.X-x)<.01 and abs(e.GetBoundingBox(True).Max.X-x)<.01)
r1=edge(x0+4300);r2=edge(x0);r2.Transform(rg.Transform.Translation(4600,0,0))
for c in [r1,r2]:
 if c.PointAtStart.Z>c.PointAtEnd.Z:c.Reverse()
sw=rg.SweepTwoRail();sw.SweepTolerance=.001;sw.AngleToleranceRadians=doc.ModelAngleToleranceRadians
short=list(sw.PerformSweep(r1,r2,[rg.LineCurve(r1.PointAtStart,r2.PointAtStart),rg.LineCurve(r1.PointAtEnd,r2.PointAtEnd)]))
joined=list(rg.Brep.JoinBreps([base]+short,.001))
if len(short)!=1 or len(joined)!=1 or joined[0].Faces.Count!=4 or not joined[0].IsValid:raise Exception('Expanded sequence failed')
b=joined[0];copy=b.DuplicateBrep();copy.Transform(rg.Transform.Translation(4600,0,0));two=list(rg.Brep.JoinBreps([b,copy],.001))
if len(two)!=1 or not two[0].IsValid:raise Exception('Repeated seam failed')
f=Rhino.FileIO.File3dm();f.Objects.AddBrep(b,Rhino.DocObjects.ObjectAttributes());f.Write(str(out/'standard-surface.3dm'),8)
cfg.update(length=4600,long_length=2000,short_length=300,sequence=['Loft2000','Sweep2_300','Loft2000','Sweep2_300'],seam_joined_two_periods=True)
(out/'standard.json').write_text(json.dumps(cfg,indent=2));result=cfg
