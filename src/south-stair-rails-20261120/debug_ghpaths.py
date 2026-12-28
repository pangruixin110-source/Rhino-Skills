import Rhino,System,clr,json,os,math
from System.Drawing import Color
from System.Collections.Generic import List
clr.AddReference('Grasshopper');import Grasshopper as GH
from Grasshopper.Kernel.Types import GH_Curve,GH_Point
from Grasshopper.Kernel.Data import GH_Path
G=Rhino.Geometry;R='.//artifacts/south-stair-rails-20261120/';H=json.load(open(R+'handrail-report.json'));assert not H['failures'];state=json.load(open(R+'bake-state.json'));known=[System.Guid(x['id'])for x in state['objects']];assert {o.Id for o in doc.Objects}==set(known)
io=GH.Kernel.GH_DocumentIO();assert io.Open(R+'20261120 扶梯栏杆制作.gh');gd=io.Document;assert not any('Placeholder'in o.GetType().FullName for o in gd.Objects)
param=next(o for o in gd.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9');param.PersistentData.Clear()
for a in H['records']:param.PersistentData.Append(GH_Curve(G.PolylineCurve([G.Point3d(*p)for p in a['points']])),GH_Path(a['index']))
plane=next(o for o in gd.Objects if o.Name=='XY Plane').Params.Input[0];plane.PersistentData.Clear()
for a in H['records']:
 z=min(p[2]for p in a['points']);plane.PersistentData.Append(GH_Point(G.Point3d(0,0,min(0,z-10))),GH_Path(a['index']))
plane.ExpireSolution(False);param.ExpireSolution(False);gd.Enabled=True;gd.NewSolution(False);errors=[]
for o in gd.Objects:
 for lev in [GH.Kernel.GH_RuntimeMessageLevel.Error,GH.Kernel.GH_RuntimeMessageLevel.Warning]:
  for m in o.RuntimeMessages(lev):errors.append({'component':o.Name,'level':str(lev),'message':m})
if errors:
 data={o.Name:[{'path':str(p),'items':[str(v)for v in o.Params.Output[0].VolatileData.get_Branch(p)]}for p in o.Params.Output[0].VolatileData.Paths]for o in gd.Objects if hasattr(o,'Params')and o.Name in ['Line SDL']}
 json.dump({'errors':errors,'data':data},open(R+'gh-failure.json','w'),indent=2)
assert not errors,errors
pipe=next(o for o in gd.Objects if o.Name=='Mesh Pipe');meshes=[v.Value for v in pipe.Params.Output[0].VolatileData.AllData(True)];assert len(meshes)==len(H['records']);assert all(m.IsValid and m.IsClosed for m in meshes)

r=[]
for p in pipe.Params.Output[0].VolatileData.Paths:
 for v in pipe.Params.Output[0].VolatileData.get_Branch(p):
  b=v.Value.GetBoundingBox(True);r.append({'path':str(p),'indices':list(p.Indices),'v':v.Value.Vertices.Count,'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]]})
j={'input_paths':[str(p)for p in param.PersistentData.Paths],'output_paths':r,'h0':H['records'][0],'hLast':H['records'][-1]};json.dump(j,open(R+'gh-path-debug.json','w'),indent=2);result={'first':r[:2],'last':r[-2:]}
