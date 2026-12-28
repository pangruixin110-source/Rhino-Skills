import hashlib, json
from pathlib import Path
from collections import Counter
import Rhino

work=Path('.//artifacts/south-allfloor-preprocess-20261201')
source_info=json.loads((work/'published-optimized-cad.json').read_text())
source=Path(doc.Path)
assert str(source)==source_info['path'] and not doc.Modified
assert hashlib.sha256(source.read_bytes()).hexdigest()==source_info['sha256']
target=source.with_name(source.stem+'-Rhino8.3dm')
assert not target.exists()
options=Rhino.FileIO.FileWriteOptions()
options.FileVersion=8
options.UpdateDocumentPath=False
options.SuppressDialogBoxes=True
options.IncludeRenderMeshes=False
options.WriteUserData=True
options.IncludeHistory=True
options.UseCompression=True
assert doc.WriteFile(str(target),options)
a=Rhino.FileIO.File3dm.Read(str(source))
b=Rhino.FileIO.File3dm.Read(str(target))
assert a.ArchiveVersion==90 and b.ArchiveVersion==80,(a.ArchiveVersion,b.ArchiveVersion)
old={o.Attributes.ObjectId:o for o in a.Objects}
new={o.Attributes.ObjectId:o for o in b.Objects}
assert old.keys()==new.keys(),(len(old),len(new),len(old.keys()-new.keys()),len(new.keys()-old.keys()))
props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def attrs(att):
    u=att.GetUserStrings()
    return [getattr(att,p) for p in props],{k:u[k] for k in u.AllKeys},att.ObjectColor.ToArgb(),list(att.GetGroupList() or [])
errors=[]
roles=Counter()
for sid,o in old.items():
    n=new[sid]
    g,h=o.Geometry,n.Geometry
    same=g.DataCRC(0)==h.DataCRC(0)
    if not same and isinstance(g,Rhino.Geometry.InstanceReferenceGeometry) and isinstance(h,Rhino.Geometry.InstanceReferenceGeometry):
        same=g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,j]==h.Xform[i,j] for i in range(4) for j in range(4))
    if not same or attrs(o.Attributes)!=attrs(n.Attributes):
        errors.append([str(sid),str(g.GetType()),same,attrs(o.Attributes)==attrs(n.Attributes)])
    if n.Attributes.GetUserString('AIRun')=='south-cad-preprocess-20261201':
        role=n.Attributes.GetUserString('AIRole')
        roles[role]+=1
        assert h.IsValid
        if role=='wall_solid':assert h.IsSolid and not h.DuplicateNakedEdgeCurves(True,True)
la={l.Id:l.DataCRC(0) for l in a.Layers}
lb={l.Id:l.DataCRC(0) for l in b.Layers}
da={d.Id:(d.Name,list(d.GetObjectIds())) for d in a.AllInstanceDefinitions}
db={d.Id:(d.Name,list(d.GetObjectIds())) for d in b.AllInstanceDefinitions}
report=dict(path=str(target),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),bytes=target.stat().st_size,
            archive_version=b.ArchiveVersion,objects=len(new),layers=len(lb),definitions=len(db),roles=dict(roles),
            differences=errors,layers_equal=la==lb,definitions_equal=da==db)
report['passed']=not errors and la==lb and da==db and roles=={'wall_solid':81,'door_plane':226,'window_plane':2403}
(work/'published-rhino8.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
result={k:v for k,v in report.items() if k!='differences'}
