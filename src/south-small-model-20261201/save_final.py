import Rhino,json
from pathlib import Path
W=Path('.//artifacts/south-small-model-20261201');J=json.loads((W/'optimization.json').read_text());D=Rhino.RhinoDoc.FromRuntimeSerialNumber(J['review_serial']);target=W/'20261201-小体积优化-第2次修改.3dm';assert not target.exists();op=Rhino.FileIO.FileWriteOptions();op.FileVersion=9;op.UseCompression=True;op.IncludeRenderMeshes=False;op.IncludePreviewImage=False;op.WriteUserData=True;op.IncludeHistory=True;op.SuppressDialogBoxes=True;op.UpdateDocumentPath=True;assert D.WriteFile(str(target),op);D.Modified=False
# Actual official command on the new, already named copy. The source is never the active save target.
assert D.Path==str(target);assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_SaveSmall',False);assert target.exists();D.Modified=False
J.update(checkpoint=J['path'],path=str(target),bytes=target.stat().st_size,official_save_small_executed=True,session_saved=True);(W/'optimization.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({'final':str(target),'bytes':target.stat().st_size,'official_SaveSmall':True,'doc_modified':D.Modified})
