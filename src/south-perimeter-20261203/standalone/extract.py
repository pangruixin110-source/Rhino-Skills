import json,hashlib,collections
from pathlib import Path
import rhino3dm as r
w=Path(__file__).resolve().parent
root=w.parent
pub=json.loads((root/'rev2/publication.json').read_text())
src=Path(pub['path'])
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
assert sha(src)==pub['sha256']
f=r.File3dm.Read(str(src))
a=json.loads((root/'build-report.json').read_text())['ids']
b=json.loads((root/'rev2/qa.json').read_text())['ids']
ids=set(a)|set(b)
assert len(ids)==1460
selected={str(o.Attributes.Id):o for o in f.Objects if str(o.Attributes.Id) in ids}
assert selected.keys()==ids
out=r.File3dm()
out.Settings.ModelUnitSystem=f.Settings.ModelUnitSystem
out.Settings.ModelAbsoluteTolerance=f.Settings.ModelAbsoluteTolerance
out.Settings.ModelAngleToleranceRadians=f.Settings.ModelAngleToleranceRadians
layer_map={}
def get_layer(i):
    if i not in layer_map:
        old=f.Layers[i]
        layer=r.Layer()
        layer.Name=old.Name
        layer.Color=old.Color
        if old.ParentLayerId.int:
            parent=next(k for k in f.Layers if k.Id==old.ParentLayerId)
            layer.ParentLayerId=out.Layers[get_layer(parent.Index)].Id
        layer_map[i]=out.Layers.Add(layer)
    return layer_map[i]

for key,o in selected.items():
    at=o.Attributes
    assert at.MaterialIndex<0 and at.LinetypeIndex<0 and not at.GroupCount
    at.LayerIndex=get_layer(at.LayerIndex)
    assert str(out.Objects.Add(o.Geometry,at))==key

path=src.with_name('20261203-南方某小学-独立围墙-Rhino8.3dm')
temp=w/path.name
assert not path.exists() and not temp.exists() and out.Write(str(temp),8)
q=r.File3dm.Read(str(temp))
assert q.ArchiveVersion==80 and len(q.Objects)==len(ids) and len(q.InstanceDefinitions)==0
assert q.Settings.ModelUnitSystem==f.Settings.ModelUnitSystem
for o in q.Objects:
    g=o.Geometry
    before=selected[str(o.Attributes.Id)].Geometry
    assert type(g) is type(before) and g.IsValid
    assert g.Encode()['data']==before.Encode()['data'],str(o.Attributes.Id)
    assert str(g.GetBoundingBox().Min)==str(before.GetBoundingBox().Min)
    assert str(g.GetBoundingBox().Max)==str(before.GetBoundingBox().Max)
assert {str(o.Attributes.Id) for o in q.Objects}==ids
import shutil
with temp.open('rb') as s,path.open('xb') as d:shutil.copyfileobj(s,d)
assert sha(path)==sha(temp)
report=dict(path=str(path),sha256=sha(path),bytes=path.stat().st_size,archive_version=80,fence=len(a),division_lines=len(b),exact_geometry=len(ids))
(w/'publication.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report)
