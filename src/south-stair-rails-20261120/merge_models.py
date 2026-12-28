import Rhino,System,json,os
from System.Drawing import Color
R='.//artifacts/south-stair-rails-20261120/';H=json.load(open(R+'handrail-report.json'));B=json.load(open(R+'gh-bake-report.json'));assert B['reopen_solve_passed'];small=Rhino.FileIO.File3dm.Read(H['path']);bars=Rhino.FileIO.File3dm.Read(B['path']);full=Rhino.FileIO.File3dm.Read(R+'建筑基准.3dm');record=[]
def target_layer(f,name,color):
 exists=next((l for l in f.Layers if l.FullPath==name),None)
 if exists:return exists.Index
 parent=next(l for l in f.Layers if l.FullPath=='AI建模');l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();l.Name=name.split('::')[-1];l.ParentLayerId=parent.Id;l.Color=Color.FromArgb(*color);f.Layers.Add(l);return next(x.Index for x in f.Layers if x.Id==l.Id)
def copy_groups(src,dst):
 remap={}
 for g in src.AllGroups:
  d=next((x for x in dst.AllGroups if x.Id==g.Id),None)
  if d is None:dst.AllGroups.Add(g);d=next(x for x in dst.AllGroups if x.Id==g.Id)
  remap[g.Index]=d.Index
 return remap
li=target_layer(small,'AI建模::扶手栏杆',(150,155,160));gr=copy_groups(bars,small)
for o in bars.Objects:
 if o.Attributes.GetUserString('AIRole')!='stair_guardrail':continue
 a=o.Attributes.Duplicate();a.LayerIndex=li;indices=list(a.GetGroupList()or[]);a.RemoveFromAllGroups()
 for i in indices:
  if i in gr:a.AddToGroup(gr[i])
 small.Objects.Add(o.Geometry.Duplicate(),a)
# Full model adds the new geometry and two layers; no original object, layer, definition, or material is edited.
layers={name:target_layer(full,name,c)for name,c in [('AI建模::扶手',(170,170,180)),('AI建模::扶手栏杆',(150,155,160))]};gr=copy_groups(small,full)
for o in small.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=layers[small.Layers[a.LayerIndex].FullPath];indices=list(a.GetGroupList()or[]);a.RemoveFromAllGroups()
 for i in indices:
  if i in gr:a.AddToGroup(gr[i])
 full.Objects.Add(o.Geometry.Duplicate(),a);record.append({'id':str(a.ObjectId),'role':a.GetUserString('AIRole'),'key':a.GetUserString('StairAssembly'),'trace':a.GetUserString('RailTrace')})
p1=R+'20261120-楼梯扶手栏杆-第2次修改.3dm';p2=R+'20261120-南方某小学楼梯扶手栏杆-第2次修改.3dm';assert not os.path.exists(p1)and not os.path.exists(p2);assert small.Write(p1,8)and full.Write(p2,8);j={'source':R+'建筑基准.3dm','standalone':p1,'full':p2,'gh':B['gh_path'],'added':record,'new_layers':list(layers),'handrail_solids':H['handrail_count'],'guardrail_meshes':B['mesh_count'],'traces':H['paths'],'assemblies':57,'posts':B['post_count'],'post_endpoint_checks':B['post_endpoint_checks']};json.dump(j,open(R+'build-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in j.items()if k!='added'}
