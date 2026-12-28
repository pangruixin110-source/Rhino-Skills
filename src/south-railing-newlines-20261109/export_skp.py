import Rhino,System,json
from System import Guid
from pathlib import Path
out=Path('.//artifacts/south-railing-newlines-20261109');opt=json.loads((out/'optimization.json').read_text());id=Guid(opt['export_mesh_id']);doc.Objects.UnselectAll();doc.Objects.FindId(id).Select(True);path=out/'20261109-栏杆-SU轻量-局部坐标.skp'
if path.exists():raise Exception('SKP exists')
ok=Rhino.RhinoApp.RunScript('_-Export "'+str(path)+'" _Enter',False)
result={'command_ok':ok,'path':str(path),'exists':path.exists(),'bytes':path.stat().st_size if path.exists() else 0}
(out/'skp-export.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
