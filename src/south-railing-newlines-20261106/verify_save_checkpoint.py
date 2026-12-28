import Rhino,System,json,hashlib,shutil,re
from System import Guid
from pathlib import Path
out=Path('.//artifacts/south-railing-newlines-20261106');st=json.loads((out/'build-state.json').read_text());folder=Path.home()/'Desktop/rhino建模文件/南方某小学'
for id in st['hidden_source_ids']:doc.Objects.Show(Guid(id),True)
doc.Objects.UnselectAll()
for id in st['ids']:doc.Objects.FindId(Guid(id)).Select(True)
if len(list(doc.Objects.GetSelectedObjects(False,False)))!=st['count']:raise Exception('Selection failed')
view=next(v for v in doc.Views if v.ActiveViewport.Name=='Perspective');doc.Views.ActiveView=view
Rhino.RhinoApp.RunScript('_Zoom _Selected',False);doc.Views.Redraw()
archive=json.loads((out/'archive-prepared.json').read_text());path=Path(archive['path'])
f=Rhino.FileIO.File3dm.Read(str(path));made=[o for o in f.Objects if o.Attributes.GetUserString('run_id')==st['run_id'] and o.Attributes.GetUserString('role') in ['Contour-Pipe-R5','顶部扶手-Pipe-R10']]
if len(made)!=st['count'] or not all(o.Geometry.IsValid and o.Geometry.IsSolid for o in made):raise Exception('Readback geometry failed')
saved={str(o.Id):int(o.Geometry.DataCRC(0)) for o in f.Objects}
if any(saved.get(i)!=v for i,v in st['source_crc'].items()):raise Exception('Source geometry changed')
helper=[l for l in f.Layers if l.FullPath=='ref::栏杆新路径-过程面']
if not helper or helper[0].IsVisible:raise Exception('Helper layer not hidden')
dest=Path(archive['desktop_path']);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if sha(path)!=archive['sha256']:raise Exception('Archive changed')
recovery=out/'栏杆建模-会话恢复.3dm'
if recovery.exists():raise Exception('Recovery exists')
if not Rhino.RhinoApp.RunScript('_-SaveAs "'+str(recovery)+'" _Enter',False):raise Exception('Recovery save failed')
result={'path':str(path),'desktop_path':str(dest),'bytes':path.stat().st_size,'sha256':sha(path),'generated':len(made),'total_objects':len(list(f.Objects)),'source_geometry_crc_equal':True,'source_count':len(st['source_crc']),'all_valid_solid':True,'process_layer_hidden':True,'recovery':str(recovery),'used_grasshopper':False};(out/'saved-model.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
