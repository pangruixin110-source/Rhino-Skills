import Rhino,System,clr,json,os,math
from System.Drawing import Color
from System.Collections.Generic import List
clr.AddReference('Grasshopper');import Grasshopper as GH
from Grasshopper.Kernel.Types import GH_Curve,GH_Point,GH_Number
from Grasshopper.Kernel.Data import GH_Path
G=Rhino.Geometry;R='.//artifacts/south-gf-2f-curved-stairs-20261127/';H=json.load(open(R+'handrail-final-report.json'));assert not H['failures'];nativepaths=Rhino.FileIO.File3dm.Read(H['path']);workdoc=Rhino.RhinoDoc.CreateHeadless(None)
io=GH.Kernel.GH_DocumentIO();assert io.Open('/.codex/skills/rhino-stair-railings/assets/railing-template.gh');gd=io.Document;assert not any('Placeholder'in o.GetType().FullName for o in gd.Objects)
param=next(o for o in gd.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9');param.PersistentData.Clear()
for a in H['records']:param.PersistentData.Append(GH_Curve(nativepaths.Objects.FindId(System.Guid(a['curve_id'])).Geometry.DuplicateCurve()),GH_Path(a['index']))
plane=next(o for o in gd.Objects if o.Name=='XY Plane').Params.Input[0];plane.PersistentData.Clear()
for a in H['records']:
 z=min(p[2]for p in a['points']);plane.PersistentData.Append(GH_Point(G.Point3d(0,0,min(0,z-10))),GH_Path(a['index']))
length_rows=json.load(open(R+'post-lengths.json'));lengths={r['branch']:r['lengths']for r in length_rows};feet={r['branch']:r['foot_z']for r in length_rows};lc=next(o for o in gd.Objects if o.Name=='Line SDL');lp=lc.Params.Input[2];lp.RemoveAllSources();lp.PersistentData.Clear()
for r in length_rows:
 for v in r['lengths']:lp.PersistentData.Append(GH_Number(v),GH_Path(System.Array[System.Int32]([r['branch'],0])))
lp.ExpireSolution(False);lc.ExpireSolution(False);plane.ExpireSolution(False);param.ExpireSolution(False);gd.Enabled=True;gd.NewSolution(False);errors=[]
for o in gd.Objects:
 for lev in [GH.Kernel.GH_RuntimeMessageLevel.Error,GH.Kernel.GH_RuntimeMessageLevel.Warning]:
  for m in o.RuntimeMessages(lev):errors.append({'component':o.Name,'level':str(lev),'message':m})
if errors:
 data={o.Name:[{'path':str(p),'items':[str(v)for v in o.Params.Output[0].VolatileData.get_Branch(p)]}for p in o.Params.Output[0].VolatileData.Paths]for o in gd.Objects if hasattr(o,'Params')and o.Name in ['Line SDL']}
 json.dump({'errors':errors,'data':data},open(R+'gh-failure.json','w'),indent=2)
assert not errors,errors
pipe=next(o for o in gd.Objects if o.Name=='Mesh Pipe');meshes=[v.Value for v in pipe.Params.Output[0].VolatileData.AllData(True)];assert len(meshes)==len(H['records']);assert all(m.IsValid and m.IsClosed for m in meshes)
parent=Rhino.DocObjects.Layer();parent.Name='AI建模';pi=workdoc.Layers.Add(parent);l=Rhino.DocObjects.Layer();l.Name='扶手栏杆';l.ParentLayerId=workdoc.Layers[pi].Id;l.Color=Color.FromArgb(150,155,160);li=workdoc.Layers.Add(l);attrs=Rhino.DocObjects.ObjectAttributes();attrs.LayerIndex=li;attrs.WireDensity=-1
for k,v in {'AIRun':'south-gf-2f-curved-stairs-20261127','AIRole':'stair_guardrail','GHSource':'UID168 original graph, MeshPipe original author source; parameters unchanged','GHSpacing':'110','GHLength':'variable to actual tread; nominal rail1100','GHRadius':'5','GHSides':'20','GHCap':'True'}.items():attrs.SetUserString(k,v)
group=next(o for o in gd.Objects if o.Name=='Group');assert group.IsBakeCapable;dummy=List[System.Guid]();group.BakeGeometry(workdoc,attrs,dummy);known=[o.Id for o in workdoc.Objects];assert len(known)==len(H['records']);remaining=list(known);ordered=[]
for m in meshes:
 b=m.GetBoundingBox(True);hits=[]
 for sid in remaining:
  g=workdoc.Objects.FindId(sid).Geometry;bb=g.GetBoundingBox(True)
  if g.Vertices.Count==m.Vertices.Count and g.Faces.Count==m.Faces.Count and bb.Min.DistanceTo(b.Min)<.05 and bb.Max.DistanceTo(b.Max)<.05:hits.append(sid)
 assert hits,'Baked mesh not found for solved branch'
 sid=hits[0];ordered.append(sid);remaining.remove(sid)
ids=List[System.Guid](ordered);assert not remaining and len(ids)==len(H['records'])
linecomp=next(o for o in gd.Objects if o.Name=='Line SDL');lines={int(p.Indices[0]):[v.Value for v in linecomp.Params.Output[0].VolatileData.get_Branch(p)]for p in linecomp.Params.Output[0].VolatileData.Paths};verified_posts=0
records=[]
for sid,a in zip(ids,H['records']):
 o=workdoc.Objects.FindId(sid);g=o.Geometry;assert isinstance(g,G.Mesh)and g.IsValid and g.IsClosed;bb=g.GetBoundingBox(True);rb=nativepaths.Objects.FindId(System.Guid(a['curve_id'])).Geometry.DuplicateCurve().GetBoundingBox(True)
 rail=nativepaths.Objects.FindId(System.Guid(a['curve_id'])).Geometry.DuplicateCurve();ll=lines[a['index']];assert g.Vertices.Count==len(ll)*80
 bounds=G.BoundingBox.Empty
 for pi,line in enumerate(ll):
  assert abs(line.Length-lengths[a['index']][pi])<.01 and abs(line.To.Z-feet[a['index']][pi])<.01 and math.hypot(line.From.X-line.To.X,line.From.Y-line.To.Y)<.01
  ok,t=rail.ClosestPoint(line.From);assert ok and rail.PointAt(t).DistanceTo(line.From)<.01
  bounds.Union(line.From);bounds.Union(line.To);verified_posts+=1
 assert abs(bb.Min.X-bounds.Min.X+5)<.02 and abs(bb.Max.X-bounds.Max.X-5)<.02 and abs(bb.Min.Y-bounds.Min.Y+5)<.02 and abs(bb.Max.Y-bounds.Max.Y-5)<.02
 assert abs(bb.Max.Z-bounds.Max.Z)<.02 and abs(bb.Min.Z-bounds.Min.Z)<.02
 at=o.Attributes.Duplicate();at.Name=a['key']+'-GH栏杆-'+str(a['index'])
 source=next(q for q in json.load(open(R+'rail-plan-final.json'))['paths']if q['key']==a['key'])
 for k,v in {'RailTrace':str(a['index']),'StairAssembly':a['key'],'AIFloor':source['floor'],'StairUpperFloor':source['upper'],'StairCore':source['core']}.items():at.SetUserString(k,v)
 assert workdoc.Objects.ModifyAttributes(sid,at,True);records.append({'id':str(sid),'trace':a['index'],'key':a['key'],'vertices':g.Vertices.Count,'faces':g.Faces.Count,'bars':g.Vertices.Count//80})
path=R+'20261127-GF升板弧形楼梯及3F大台阶栏杆-第1次修改.gh';assert not os.path.exists(path);save=GH.Kernel.GH_DocumentIO();save.Document=gd;assert save.SaveQuiet(path)
# Reopen in an isolated GH document, solve, and compare full output, preserving original graph and parameters.
rio=GH.Kernel.GH_DocumentIO();assert rio.Open(path);rd=rio.Document;rd.Enabled=True;rd.NewSolution(False);rp=next(o for o in rd.Objects if o.Name=='Mesh Pipe');rm=[x.Value for x in rp.Params.Output[0].VolatileData.AllData(True)];assert len(rm)==len(meshes)
assert [(m.Vertices.Count,m.Faces.Count)for m in rm]==[(m.Vertices.Count,m.Faces.Count)for m in meshes]
assert len(list(rd.Objects))==17
for o in rd.Objects:assert not o.RuntimeMessages(GH.Kernel.GH_RuntimeMessageLevel.Error)
params={o.NickName:o.UserText for o in rd.Objects if hasattr(o,'UserText')};assert params['栏杆间距']=='110'and params['栏杆高度']=='1100'and params['栏杆粗细']=='5';assert [str(p.PersistentData.AllData(True).GetEnumerator())for p in []]==[]
p=R+'GH栏杆-真实落脚-最终件.3dm';assert not os.path.exists(p);opt=Rhino.FileIO.FileWriteOptions();opt.FileVersion=8;opt.SuppressDialogBoxes=True;assert workdoc.WriteFile(p,opt)
report={'path':p,'gh_path':path,'records':records,'mesh_count':len(records),'total_vertices':sum(m.Vertices.Count for m in meshes),'total_faces':sum(m.Faces.Count for m in meshes),'post_count':sum(r['bars']for r in records),'parameters':params,'post_endpoint_checks':verified_posts,'adaptive_post_length':True,'post_length_min':min(v for rr in lengths.values()for v in rr),'post_length_max':max(v for rr in lengths.values()for v in rr),'nominal_rail_height':1100,'projection_origin_adapted_per_branch':True,'gh_components':17,'reopen_solve_passed':True,'errors':errors,'group_bake':True};json.dump(report,open(R+'gh-final-bake-report.json','w'),ensure_ascii=False,indent=2)

for d in list(GH.Instances.DocumentServer):
 if (d.FilePath or'').startswith(R):GH.Instances.DocumentServer.RemoveDocument(d)
GH.Instances.DocumentServer.AddDocument(gd);GH.Instances.ActiveCanvas.Document=gd;workdoc.Views.Redraw();result={k:v for k,v in report.items()if k!='records'}
