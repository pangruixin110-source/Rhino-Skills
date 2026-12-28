import Rhino,System,json,os
from pathlib import Path
W=Path('.//artifacts/south-landscape-stairs-20261126');source='.//artifacts/south-update-20261125/20261125-教学楼墙门窗楼板及操场大台阶-第6次修改.3dm';F=Rhino.FileIO.File3dm.Read(source);removed=[]
for o in list(F.Objects):
 a=o.Attributes
 if 'grand-playground'in(a.GetUserString('StairCore')or''):
  removed.append(str(a.ObjectId));assert F.Objects.Delete(a.ObjectId)
layers={l.FullPath:l.Index for l in F.Layers};added=[]
for fn,layer in [('grand-open-parts.3dm','AI建模::建-楼梯'),('扶手扫略-过程件.3dm','AI建模::扶手'),('GH栏杆烘焙-接头修顺.3dm','AI建模::扶手栏杆')]:
 part=Rhino.FileIO.File3dm.Read(str(W/fn))
 for o in part.Objects:
  a=o.Attributes.Duplicate();a.LayerIndex=layers[layer];a.SetUserString('SourceCADMailUID','175');a.SetUserString('StairType','landscape');added.append(str(F.Objects.Add(o.Geometry.Duplicate(),a)))
path=W/'阶段检查点-仅3F大台阶已改-1F2F待标高.3dm';assert F.Write(str(path),8);A=Rhino.FileIO.File3dm.Read(source);B=Rhino.FileIO.File3dm.Read(str(path));dest={str(o.Attributes.ObjectId):o for o in B.Objects};unchanged=0
for o in A.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in removed:continue
 n=dest[sid];assert o.Geometry.DataCRC(0)==n.Geometry.DataCRC(0),sid;assert all(getattr(o.Attributes,k)==getattr(n.Attributes,k)for k in ['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','WireDensity']),sid;assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert {k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys}=={k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys};unchanged+=1
assert len(removed)==10 and len(added)==10
report={'stage':'3F grand stair completed; 1F/2F elevations require user answer','source':source,'path':str(path),'removed':removed,'added':added,'unchanged_objects_crc':unchanged,'not_final_not_emailed':True};(W/'checkpoint-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({'checkpoint':str(path),'unchanged':unchanged,'removed':len(removed),'added':len(added)})
