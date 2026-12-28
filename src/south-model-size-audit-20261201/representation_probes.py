import Rhino,System,json,base64,hashlib
from pathlib import Path
from collections import Counter,defaultdict
W=Path('.//artifacts/south-model-size-audit-20261201');F=Rhino.FileIO.File3dm.Read(json.loads((W/'audit.json').read_text())['source']);G=Rhino.Geometry;op=Rhino.FileIO.SerializationOptions();op.WriteRenderMeshes=False;op.WriteAnalysisMeshes=False
def size(g):return len(base64.b64decode(json.loads(g.ToJSON(op))['data']))
strings={'before':0,'after_remove_userstrings':0};converted=defaultdict(lambda:Counter());samples=[]
for o in F.Objects:
 a=o.Attributes.Duplicate();strings['before']+=size(a);a.DeleteAllUserStrings();strings['after_remove_userstrings']+=size(a)
 l=F.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath;g=o.Geometry
 if not l.startswith('AI建模::')or not isinstance(g,G.Brep):continue
 if g.Faces.Count>100:continue
 ok,e=g.TryGetExtrusion(.001)
 if not ok or not e or not e.IsValid:continue
 b=e.ToBrep();bb=g.GetBoundingBox(True);bc=b.GetBoundingBox(True)
 if bb.Min.DistanceTo(bc.Min)>.001 or bb.Max.DistanceTo(bc.Max)>.001:continue
 if g.IsSolid:
  v=abs(G.VolumeMassProperties.Compute(g).Volume);v2=abs(G.VolumeMassProperties.Compute(b).Volume)
  if abs(v-v2)>max(.001,v*1e-8):continue
 before=size(g);after=size(e);d=converted[l];d['candidates']+=1;d['brep_no_cache_bytes']+=before;d['extrusion_no_cache_bytes']+=after
 if len(samples)<6:samples.append({'layer':l,'id':str(o.Attributes.ObjectId),'before':before,'after':after,'faces':g.Faces.Count})
wall_types=Counter();planar=0;count=0;curve_types=Counter()
for o in F.Objects:
 if F.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath not in ['AI建模::建-墙-砖','AI建模::宿舍::墙体']:continue
 for f in o.Geometry.Faces:
  wall_types[f.UnderlyingSurface().GetType().Name]+=1;count+=1;planar+=f.IsPlanar(.001)
 for e in o.Geometry.Edges:curve_types[e.DuplicateCurve().GetType().Name]+=1
R={'attribute_strings':strings,'extrusion_candidates':[{'layer':k,**v}for k,v in converted.items()],'samples':samples,'wall_surfaces':wall_types,'wall_planar_faces':planar,'wall_faces':count,'wall_edge_curve_types':curve_types};(W/'representation-probes.json').write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding='utf-8');print(R)
