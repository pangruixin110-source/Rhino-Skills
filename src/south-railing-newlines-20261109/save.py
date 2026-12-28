import Rhino,System,json,hashlib
from System import Guid
from pathlib import Path
out=Path('.//artifacts/south-railing-newlines-20261109');st=json.loads((out/'build-state.json').read_text());plan=json.loads((out/'output-plan.json').read_text());path=Path(plan['path'])
if path.exists():raise Exception('Target exists')
for id in st['hidden_source_ids']:doc.Objects.Show(Guid(id),True)
doc.Objects.UnselectAll()
for id in st['ids']:doc.Objects.FindId(Guid(id)).Select(True)
if len(list(doc.Objects.GetSelectedObjects(False,False)))!=st['count']:raise Exception('Selection mismatch')
doc.Views.ActiveView=next(v for v in doc.Views if v.ActiveViewport.Name=='Perspective');Rhino.RhinoApp.RunScript('_Zoom _Selected',False);doc.Views.Redraw()
opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=8;opts.IncludeRenderMeshes=False;opts.UpdateDocumentPath=False
if not doc.WriteFile(str(path),opts):raise Exception('Save failed')
f=Rhino.FileIO.File3dm.Read(str(path));made=[o for o in f.Objects if o.Attributes.GetUserString('run_id')==st['run_id'] and o.Attributes.GetUserString('role') in ['Contour-Pipe-R5','顶部扶手-Pipe-R10']]
if len(made)!=st['count'] or not all(o.Geometry.IsValid and o.Geometry.IsSolid for o in made):raise Exception('Geometry readback failed')
crcs={str(o.Id):int(o.Geometry.DataCRC(0)) for o in f.Objects}
if any(crcs.get(i)!=v for i,v in st['source_crc'].items()):raise Exception('Source changed')
helpers=[l for l in f.Layers if l.FullPath in ['ref::栏杆新路径-过程面','ref::原始路径连接']]
if len(helpers)!=2 or any(l.IsVisible for l in helpers):raise Exception('Helper layer state mismatch')
recovery=out/'栏杆建模-会话恢复.3dm'
if recovery.exists():raise Exception('Recovery target exists')
if not Rhino.RhinoApp.RunScript('_-SaveAs "'+str(recovery)+'" _Enter',False):raise Exception('Recovery save failed')
result={'path':str(path),'desktop_path':plan['desktop_path'],'generated':len(made),'total_objects':len(list(f.Objects)),'source_count':len(st['source_crc']),'source_geometry_crc_equal':True,'all_valid_solid':True,'process_layer_hidden':True,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'recovery':str(recovery),'used_grasshopper':False};(out/'saved-model.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
