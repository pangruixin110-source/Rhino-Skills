import Rhino,System,clr,json,os
from System import Array
from System.Collections.Generic import List
clr.AddReference('Grasshopper');import Grasshopper as GH
clr.AddReference('Microsoft.CodeAnalysis');clr.AddReference('Microsoft.CodeAnalysis.CSharp')
from Microsoft.CodeAnalysis import MetadataReference,SyntaxTree,OutputKind
from Microsoft.CodeAnalysis.CSharp import CSharpCompilation,CSharpSyntaxTree,CSharpCompilationOptions
R='.//artifacts/south-stair-rails-20261120/'
s=open(R+'chromodoris-source/MeshPipeComponent.cs',encoding='utf-8-sig').read().replace('return Chromodoris.Properties.Resources.Icon_MeshPipe;','return null;')
refs=List[MetadataReference]();paths=set(str(System.AppContext.GetData('TRUSTED_PLATFORM_ASSEMBLIES')).split(os.pathsep))
for a in System.AppDomain.CurrentDomain.GetAssemblies():
 if not a.IsDynamic:
  try:paths.add(a.Location)
  except:pass
for p in paths:
 if not p or not os.path.isfile(p):continue
 try:refs.Add(MetadataReference.CreateFromFile(p))
 except:pass
comp=CSharpCompilation.Create('Chromodoris.MeshPipe.Source',Array[SyntaxTree]([CSharpSyntaxTree.ParseText(s)]),refs,CSharpCompilationOptions(OutputKind.DynamicallyLinkedLibrary))
p=R+'chromodoris-source/Chromodoris.MeshPipe.Source.dll';fs=System.IO.File.Create(p);e=comp.Emit(fs);fs.Close();assert e.Success,'\n'.join(str(x)for x in e.Diagnostics)
asm=System.Reflection.Assembly.LoadFrom(p);typ=asm.GetType('Chromodoris.Components.MeshPipeComponent');instance=System.Activator.CreateInstance(typ)
proxytypes=[t for t in GH.Instances.ComponentServer.GetType().Assembly.GetTypes()if t.Name=='GH_ObjectProxy'];result={'dll':p,'guid':str(instance.ComponentGuid),'proxy_constructors':[[str(c)for c in t.GetConstructors()]for t in proxytypes]};json.dump(result,open(R+'restored-component.json','w'),indent=2)
