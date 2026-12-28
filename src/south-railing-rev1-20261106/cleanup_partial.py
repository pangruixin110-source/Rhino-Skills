import Rhino,json
from pathlib import Path
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.NormalObjects=True;settings.HiddenObjects=True;settings.LockedObjects=True
objs=list(doc.Objects.GetObjectList(settings));ids=[o.Id for o in objs if o.Attributes.GetUserString('run_id')=='south-railing-rev1-20261106']
for id in ids:doc.Objects.Delete(id,True)
result={'removed_partial':len(ids),'source_and_previous_retained':True}
