import Rhino,System,json,hashlib,base64
from pathlib import Path
from collections import Counter,defaultdict
W=Path('.//artifacts/south-model-size-audit-20261201');A=json.loads((W/'audit.json').read_text());S=A['source'];G=Rhino.Geometry
def opt(mesh=True,user=True):
 o=Rhino.FileIO.File3dmWriteOptions();o.Version=8;o.SaveUserData=user
 for t in [Rhino.DocObjects.ObjectType.Brep,Rhino.DocObjects.ObjectType.Extrusion,Rhino.DocObjects.ObjectType.SubD]:o.EnableRenderMeshes(t,mesh);o.EnableAnalysisMeshes(t,mesh)
 return o
f=Rhino.FileIO.File3dm.Read(S);rows=[]
for name,options in [('原样重存',opt()),('不保存显示缓存',opt(False)),('不保存显示缓存及用户数据-仅诊断',opt(False,False))]:
 p=W/(name+'-诊断副本.3dm');assert not p.exists();assert f.Write(str(p),options);r=Rhino.FileIO.File3dm.Read(str(p));assert r.Objects.Count==f.Objects.Count
 rows.append({'name':name,'path':str(p),'bytes':p.stat().st_size,'objects':r.Objects.Count})
 if name=='不保存显示缓存':
  old={str(o.Attributes.ObjectId):o for o in f.Objects};now={str(o.Attributes.ObjectId):o for o in r.Objects};assert old.keys()==now.keys()
  so=Rhino.FileIO.SerializationOptions();so.WriteRenderMeshes=False;so.WriteAnalysisMeshes=False
  for sid,o in old.items():
   assert o.Geometry.ToJSON(so)==now[sid].Geometry.ToJSON(so),(sid,'no-cache shape mismatch')
  rows[-1]['geometry_without_cache_exact_match']=True
compact={'before_bytes':0,'after_bytes':0,'changed':0};so=Rhino.FileIO.SerializationOptions();so.WriteRenderMeshes=False;so.WriteAnalysisMeshes=False
for o in f.Objects:
 if not isinstance(o.Geometry,G.Brep):continue
 g=o.Geometry.DuplicateBrep();a=len(base64.b64decode(json.loads(g.ToJSON(so))['data']));g.Compact();b=len(base64.b64decode(json.loads(g.ToJSON(so))['data']));compact['before_bytes']+=a;compact['after_bytes']+=b;compact['changed']+=a!=b
(W/'save-probes.json').write_text(json.dumps({'files':rows,'compact':compact},ensure_ascii=False,indent=2),encoding='utf-8');print(rows);print('Compact',compact)
