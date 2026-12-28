import Rhino,System,json
from System import Guid
from pathlib import Path
out=Path('.//artifacts/south-railing-newlines-20261109');st=json.loads((out/'build-state.json').read_text());opt=json.loads((out/'optimization.json').read_text());obj=doc.Objects.FindId(Guid(opt['export_mesh_id']))
if obj is not None:
 if obj.Attributes.GetUserString('role')!='temporary-su-export':raise Exception('Temporary object ownership mismatch')
 doc.Objects.Delete(obj,True)
doc.Objects.UnselectAll()
for id in st['ids']:doc.Objects.FindId(Guid(id)).Select(True)
view=next(v for v in doc.Views if v.ActiveViewport.Name=='Perspective');doc.Views.ActiveView=view;Rhino.RhinoApp.RunScript('_Zoom _Selected',False);doc.Views.Redraw()
result={'temporary_mesh_removed':doc.Objects.FindId(Guid(opt['export_mesh_id'])) is None,'selected_precision':len(list(doc.Objects.GetSelectedObjects(False,False))),'current_recovery':doc.Path,'saved':Rhino.RhinoApp.RunScript('_-Save _Enter',False)}
(out/'final-scene.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
