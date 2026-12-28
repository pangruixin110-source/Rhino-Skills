import Rhino,System,clr,os,json
from pathlib import Path
from System import Array
from System.Collections.Generic import List
clr.AddReference('Microsoft.CodeAnalysis');clr.AddReference('Microsoft.CodeAnalysis.CSharp')
from Microsoft.CodeAnalysis import MetadataReference,SyntaxTree,OutputKind
from Microsoft.CodeAnalysis.CSharp import CSharpCompilation,CSharpSyntaxTree,CSharpCompilationOptions
W=Path('.//artifacts/south-stairs-source-rebuild-20261126');refs=List[MetadataReference]();paths=set(str(System.AppContext.GetData('TRUSTED_PLATFORM_ASSEMBLIES')).split(os.pathsep))
for a in System.AppDomain.CurrentDomain.GetAssemblies():
 if not a.IsDynamic:
  try:paths.add(a.Location)
  except:pass
for p in paths:
 if not p or not os.path.isfile(p):continue
 try:refs.Add(MetadataReference.CreateFromFile(p))
 except:pass
trees=Array[SyntaxTree]([CSharpSyntaxTree.ParseText(p.read_text())for p in sorted((W/'source').glob('*.cs'))]);comp=CSharpCompilation.Create('south.FinalStairs.Source',trees,refs,CSharpCompilationOptions(OutputKind.DynamicallyLinkedLibrary));path=str(W/'south.FinalStairs.Source.dll');fs=System.IO.File.Create(path);e=comp.Emit(fs);fs.Close();errors=[str(x)for x in e.Diagnostics if str(x.Severity)=='Error'];(W/'compile-report.json').write_text(json.dumps({'success':e.Success,'errors':errors,'host':str(Rhino.RhinoApp.Version)},indent=2));assert e.Success,'\n'.join(errors);asm=System.Reflection.Assembly.LoadFrom(path);print('Source core compiled and loaded',asm.GetName().Name)
