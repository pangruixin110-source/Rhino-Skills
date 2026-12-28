import Rhino,System,clr,json,os
from System import Array
from System.Collections.Generic import List
clr.AddReference('Grasshopper');import Grasshopper as GH
clr.AddReference('Microsoft.CodeAnalysis');clr.AddReference('Microsoft.CodeAnalysis.CSharp')
from Microsoft.CodeAnalysis import MetadataReference,SyntaxTree,OutputKind
from Microsoft.CodeAnalysis.CSharp import CSharpCompilation,CSharpSyntaxTree,CSharpCompilationOptions
R='.//artifacts/south-stair-rails-20261120/'
s=open(R+'chromodoris-source/MeshPipeComponent.cs',encoding='utf-8-sig').read().replace('return Chromodoris.Properties.Resources.Icon_MeshPipe;','return null;')
s+='''\nnamespace Chromodoris {public class SourceInfo : Grasshopper.Kernel.GH_AssemblyInfo { public override string Name=>"Chromodoris MeshPipe (author source)"; public override System.Drawing.Bitmap Icon=>null; public override string Description=>"Original MeshPipe source, icon omitted"; public override System.Guid Id=>new System.Guid("ef7576a5-d60a-4a77-9445-432c395fbdf9"); public override string AuthorName=>"Cameron Newnham"; public override string AuthorContact=>"https://github.com/camnewnham/ChromodorisGH";}}'''
p=R+'chromodoris-source/Chromodoris.MeshPipe.Restored2.gha'
asm=System.Reflection.Assembly.LoadFrom(p);instance=System.Activator.CreateInstance(asm.GetType('Chromodoris.Components.MeshPipeComponent'));info=System.Activator.CreateInstance(asm.GetType('Chromodoris.SourceInfo'));
server=GH.Instances.ComponentServer
if server.FindAssembly(info.Id) is None:server.AddProxyLibraryInfo(info)
B=System.Reflection.BindingFlags;pt=server.GetType().Assembly.GetType('Grasshopper.Kernel.GH_CompiledObjectProxy');ctor=next(c for c in pt.GetConstructors(B.Public|B.NonPublic|B.Instance)if len(c.GetParameters())==2);proxy=ctor.Invoke(Array[System.Object]([instance,info]));assert server.AddProxy(proxy)
io=GH.Kernel.GH_DocumentIO();assert io.Open(R+'20261120 扶梯栏杆制作.gh');gd=io.Document;gd.Enabled=False;params=[]
for o in gd.Objects:
 row={'name':o.Name,'nick':o.NickName,'id':str(o.InstanceGuid),'type':o.GetType().FullName}
 if hasattr(o,'UserText'):row['value']=o.UserText
 if hasattr(o,'Value'):row['value']=str(o.Value)
 if hasattr(o,'Params'):row['inputs']=[{'name':p.Name,'data':[str(v)for v in p.PersistentData.AllData(True)]if hasattr(p,'PersistentData')else[]}for p in o.Params.Input]
 params.append(row)
json.dump(params,open(R+'gh-parameters.json','w'),ensure_ascii=False,indent=2)
G=Rhino.Geometry;f=Rhino.FileIO.File3dm.Read(R+'建筑基准.3dm');rows=[]
for o in f.Objects:
 a=o.Attributes
 if a.GetUserString('AIRole')!='stair_solid':continue
 g=o.Geometry;u=a.GetUserStrings();row={'id':str(a.ObjectId),'name':a.Name,'us':{k:u[k]for k in u.AllKeys},'faces':[],'diagonal_edges':[]}
 for face in g.Faces:
  ok,plane=face.TryGetPlane(.01)
  if not ok:continue
  nz=plane.Normal.Z*(-1 if face.OrientationIsReversed else 1)
  if nz<.9:continue
  loops=[]
  for l in face.Loops:
   c=l.To3dCurve();segs=c.DuplicateSegments()or[c];ps=[[s.PointAtStart.X,s.PointAtStart.Y,s.PointAtStart.Z]for s in segs];ps.append(ps[0]);loops.append(ps)
  am=G.AreaMassProperties.Compute(face);row['faces'].append({'z':plane.Origin.Z,'area':am.Area,'loops':loops,'centroid':[am.Centroid.X,am.Centroid.Y,am.Centroid.Z]})
 for e in g.Edges:
  p=e.PointAtStart;q=e.PointAtEnd
  if abs(p.Z-q.Z)>.01 and ((p.X-q.X)**2+(p.Y-q.Y)**2)**.5>5:row['diagonal_edges'].append([[p.X,p.Y,p.Z],[q.X,q.Y,q.Z]])
 rows.append(row)
json.dump(rows,open(R+'stair-surfaces.json','w'),ensure_ascii=False,indent=2);result={'registered':True,'parameters':params,'stairs':len(rows)}
