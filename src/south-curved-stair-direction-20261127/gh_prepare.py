import Rhino,System,clr,json
from pathlib import Path
from System.Collections.Generic import List
clr.AddReference('Grasshopper');import Grasshopper as GH
from Grasshopper.Kernel.Types import GH_Curve,GH_Point
from Grasshopper.Kernel.Data import GH_Path
G=Rhino.Geometry;W=Path('.//artifacts/south-curved-stair-direction-20261127');H=json.loads((W/'handrail-final-report.json').read_text());assert not H['failures'];nativepaths=Rhino.FileIO.File3dm.Read(H['path']);io=GH.Kernel.GH_DocumentIO();assert io.Open('/.codex/skills/rhino-stair-railings/assets/railing-template.gh');gd=io.Document;param=next(o for o in gd.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9');param.PersistentData.Clear()
for a in H['records']:param.PersistentData.Append(GH_Curve(nativepaths.Objects.FindId(System.Guid(a['curve_id'])).Geometry.DuplicateCurve()),GH_Path(a['index']))
plane=next(o for o in gd.Objects if o.Name=='XY Plane').Params.Input[0];plane.PersistentData.Clear()
for a in H['records']:plane.PersistentData.Append(GH_Point(G.Point3d(0,0,min(0,min(p[2]for p in a['points'])-10))),GH_Path(a['index']))
plane.ExpireSolution(False);param.ExpireSolution(False);gd.Enabled=True;gd.NewSolution(False);lines=next(o for o in gd.Objects if o.Name=='Line SDL').Params.Output[0].VolatileData;rows=[]
for p in lines.Paths:rows.append({'branch':int(p.Indices[0]),'lines':[[[v.Value.From.X,v.Value.From.Y,v.Value.From.Z],[v.Value.To.X,v.Value.To.Y,v.Value.To.Z]]for v in lines.get_Branch(p)]})
(W/'gh-initial-lines.json').write_text(json.dumps(rows));save=GH.Kernel.GH_DocumentIO();save.Document=gd;assert save.SaveQuiet(str(W/'栏杆-轨道及初始杆长-过程.gh'));print('GH initial branches',len(rows),'posts',sum(len(r['lines'])for r in rows))
