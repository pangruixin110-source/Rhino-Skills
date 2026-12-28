import Rhino,System,json,os
R='.//artifacts/south-stairs-20261118/';j=json.load(open(R+'gf-core-built.json'));source=R+'20261117-建模立面（无cad） (2).3dm';f=Rhino.FileIO.File3dm.Read(source)
l=doc.Layers[doc.Objects.FindId(System.Guid(j['created_ids'][0])).Attributes.LayerIndex];nl=Rhino.DocObjects.Layer();nl.Name=l.Name;nl.ParentLayerId=l.ParentLayerId;nl.Id=l.Id;nl.Color=l.Color;f.Layers.Add(nl);idx=next(a.Index for a in f.Layers if a.Id==nl.Id)
for sid in j['created_ids']:
 o=doc.Objects.FindId(System.Guid(sid));a=o.Attributes.Duplicate();a.LayerIndex=idx;assert f.Objects.Add(o.Geometry,a)!=System.Guid.Empty
p=R+'20261118-楼梯建模-过程检查点01.3dm';assert not os.path.exists(p);assert f.Write(p,8);v=Rhino.FileIO.File3dm.Read(p);lookup={str(o.Attributes.ObjectId):o for o in v.Objects};base=json.load(open(R+'baseline.json'))
for row in base['objects']:assert lookup[row['id']].Geometry.DataCRC(0)==row['crc']
result={'saved':p,'original_geometry_preserved':len(base['objects']),'new_stair_solids':3,'status':'incomplete_working_checkpoint_not_delivery'};json.dump(result,open(R+'checkpoint01.json','w'),ensure_ascii=False,indent=2)
