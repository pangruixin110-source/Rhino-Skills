import Rhino,System,json
from System.Drawing import Color
from pathlib import Path
D=__rhino_doc__;W=Path('.//artifacts/south-landscape-stairs-20261126');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);new={x['id']for x in J['added']}
# The GUI is an isolated task session. Remove only tracked superseded stairs/preview copies.
for x in J['removed']:
 sid=System.Guid(x['id']);D.Objects.Show(sid,True);D.Objects.Unlock(sid,True)
 if D.Objects.FindId(sid):D.Objects.Delete(sid,True)
for sid in json.loads((W/'grand-preview-ids.json').read_text()):
 if sid not in new and D.Objects.FindId(System.Guid(sid)):D.Objects.Delete(System.Guid(sid),True)
L={l.FullPath:l.Index for l in D.Layers}
for l in F.Layers:
 if l.FullPath in L or not l.FullPath.startswith('AI建模::景观台阶'):continue
 parts=l.FullPath.split('::');parentpath='::'.join(parts[:-1]);parentidx=L[parentpath];c=Rhino.DocObjects.Layer();c.Name=parts[-1];c.ParentLayerId=D.Layers[parentidx].Id;c.Color=l.Color;L[l.FullPath]=D.Layers.Add(c)
for o in F.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid not in new:continue
 a=o.Attributes.Duplicate();a.LayerIndex=L[F.Layers[a.LayerIndex].FullPath]
 old=D.Objects.FindId(a.ObjectId)
 if old:D.Objects.Show(old.Id,True);D.Objects.Replace(old.Id,o.Geometry);D.Objects.ModifyAttributes(old.Id,a,True)
 else:assert D.Objects.Add(o.Geometry.Duplicate(),a)!=System.Guid.Empty
 if a.GetUserString('AIRole')=='stair_handrail_path':D.Objects.Hide(a.ObjectId,True)
 else:D.Objects.Show(a.ObjectId,True)
# Hide original-context objects for the required selected-parts overview; final output file keeps baseline visibility.
s=Rhino.DocObjects.ObjectEnumeratorSettings();s.HiddenObjects=True;s.LockedObjects=True;hidden=[]
for o in list(D.Objects.GetObjectList(s)):
 if str(o.Id)not in new and not o.IsHidden and not o.IsLocked:
  if D.Objects.Hide(o.Id,True):hidden.append(str(o.Id))
try:
 import Grasshopper as GH
 for gd in GH.Instances.DocumentServer:gd.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
except Exception as e:print('GH preview',str(e))
D.Objects.UnselectAll();selected=[]
for x in J['added']:
 if x['role']=='stair_handrail_path':continue
 o=D.Objects.FindId(System.Guid(x['id']));assert o;o.Select(True);selected.append(str(o.Id))
assert len(list(D.Objects.GetSelectedObjects(False,False)))==19
D.Views.Redraw();(W/'review-selected.json').write_text(json.dumps(selected));print('selected',len(selected))
