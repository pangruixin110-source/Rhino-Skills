import Rhino,System,json,os
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';J=json.load(open(R+'grand-merge-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);old=[o for o in f.Objects if o.Attributes.GetUserString('BuildingZone')=='Teaching'and o.Attributes.GetUserString('AIRole')=='wall_solid'];removed=[str(o.Attributes.ObjectId)for o in old]
for o in old:assert f.Objects.Delete(o.Attributes.ObjectId)
parts=Rhino.FileIO.File3dm.Read(R+'wall-parts.3dm');li=next(l.Index for l in f.Layers if l.FullPath=='AI建模::建-墙-砖');ids=[]
for o in parts.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=li;a.SetUserString('DoorDepthBasis','measured actual jamb sections;100/200/300; hinge plane retained');f.Objects.AddBrep(o.Geometry.DuplicateBrep(),a);ids.append(str(a.ObjectId))
path=R+'20261125-教学楼墙门窗楼板及操场大台阶-第2次修改.3dm';assert not os.path.exists(path);assert f.Write(path,8);br=json.load(open(R+'building-report.json'));br['walls']=ids;br['path']=path;json.dump(br,open(R+'building-report.json','w'),ensure_ascii=False,indent=2);J['checkpoint']=J['path'];J['path']=path;J['wall_ids']=ids;J['replaced_checkpoint_wall_ids']=removed;json.dump(J,open(R+'final-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'walls':len(ids)}
