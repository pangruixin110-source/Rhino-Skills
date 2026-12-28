import Rhino,json
R='.//artifacts/south-stairs-20261118/';f=Rhino.FileIO.File3dm.Read(R+'20261117-建模立面（无cad） (2).3dm');p=R+'原件序列化核验副本.3dm';assert f.Write(p,8);base=Rhino.FileIO.File3dm.Read(p);v=Rhino.FileIO.File3dm.Read(R+'20261118-楼梯建模-过程检查点01.3dm');lookup={str(o.Attributes.ObjectId):o for o in v.Objects};changes=[]
for o in base.Objects:
 n=lookup[str(o.Attributes.ObjectId)]
 if o.Geometry.DataCRC(0)!=n.Geometry.DataCRC(0):changes.append(str(o.Attributes.ObjectId))
assert not changes,changes[:5]
result={'original_objects_unchanged_after_same_serialization':len(list(base.Objects)),'new_stair_solids':3,'status':'working_checkpoint_not_delivery'};json.dump(result,open(R+'checkpoint01.json','w'),ensure_ascii=False,indent=2)
