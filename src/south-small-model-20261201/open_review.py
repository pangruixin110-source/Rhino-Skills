import Rhino,json
from pathlib import Path
W=Path('.//artifacts/south-small-model-20261201');J=json.loads((W/'optimization.json').read_text());assert __rhino_doc__.Objects.Count==0 and not __rhino_doc__.Modified
assert Rhino.RhinoApp.RunScript(__rhino_doc__.RuntimeSerialNumber,'_-Open "'+J['path']+'" _Enter',False)
docs=[d for d in Rhino.RhinoDoc.OpenDocuments()if d.Path==J['path']];assert len(docs)==1;D=docs[0]
J['review_serial']=int(D.RuntimeSerialNumber);(W/'optimization.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({'review_serial':int(D.RuntimeSerialNumber),'name':D.Name,'count':D.Objects.Count})
