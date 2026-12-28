import Rhino,System,clr,json
clr.AddReference('Grasshopper');import Grasshopper as GH
from Grasshopper.Kernel.Types import GH_Curve
from Grasshopper.Kernel.Data import GH_Path
G=Rhino.Geometry;R='.//artifacts/south-stair-rails-20261120/';f=Rhino.FileIO.File3dm.Read(R+'20261120 楼梯栏杆制作.3dm');curves=[o.Geometry for o in f.Objects if f.Layers[o.Attributes.LayerIndex].FullPath=='扶手线'];profile=next(o.Geometry for o in f.Objects if f.Layers[o.Attributes.LayerIndex].FullPath=='扶手截面线');io=GH.Kernel.GH_DocumentIO();assert io.Open(R+'20261120 扶梯栏杆制作.gh');gd=io.Document;param=next(o for o in gd.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9');param.PersistentData.Clear()
for i,c in enumerate(curves):param.PersistentData.Append(GH_Curve(c),GH_Path(i))
param.ExpireSolution(False);gd.Enabled=True;gd.NewSolution(False);errs=[]
for o in gd.Objects:
 for lev in [GH.Kernel.GH_RuntimeMessageLevel.Error,GH.Kernel.GH_RuntimeMessageLevel.Warning]:
  for m in o.RuntimeMessages(lev):errs.append({'component':o.Name,'level':str(lev),'message':m})
pipe=next(o for o in gd.Objects if o.Name=='Mesh Pipe');out=[v.Value for v in pipe.Params.Output[0].VolatileData.AllData(True)];reference=[o.Geometry for o in f.Objects if isinstance(o.Geometry,G.Mesh)];stats=[]
for m in out:
 b=m.GetBoundingBox(True);stats.append({'vertices':m.Vertices.Count,'faces':m.Faces.Count,'valid':m.IsValid,'closed':m.IsClosed,'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]]})
sweep=G.SweepOneRail();sweep.SweepTolerance=.01;sweep.AngleToleranceRadians=.01;sweep.SetToRoadlikeTop();sweep.MiterType=1;bs=sweep.PerformSweep(curves[0],profile);sweeps=[]
for b in bs or[]:
 c=b.CapPlanarHoles(.01);sweeps.append({'valid':c.IsValid,'solid':c.IsSolid,'faces':c.Faces.Count})
r={'global_solve':GH.Kernel.GH_Document.EnableSolutions,'errors':errs,'mesh_outputs':stats,'reference_meshes':[{'vertices':m.Vertices.Count,'faces':m.Faces.Count}for m in reference],'sweep':sweeps,'group_bake_methods':[str(m)for m in next(o for o in gd.Objects if o.Name=='Group').GetType().GetMethods()if m.Name=='BakeGeometry']};json.dump(r,open(R+'sample-test.json','w'),ensure_ascii=False,indent=2);result=r
