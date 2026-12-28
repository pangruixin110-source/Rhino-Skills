import Rhino,System,clr,json,os
from System import Array
from System.Collections.Generic import List
Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Grasshopper',False)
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
result={'registered':True}
