import Rhino,System,json,os
R='.//artifacts/south-update-20261125/';J=json.load(open(R+'final-report.json'));B=json.load(open(R+'building-report.json'));f=Rhino.FileIO.File3dm.Read(J['path'])
for sid in B['walls']:
 guid=System.Guid(sid);o=f.Objects.FindId(guid);g=o.Geometry.DuplicateBrep();a=doc.Objects.FindId(guid).Attributes.Duplicate();assert a.GetUserString('AIFloor')is not None;assert f.Objects.Delete(guid);f.Objects.AddBrep(g,a)
p=R+'20261125-教学楼墙门窗楼板及操场大台阶-第5次修改.3dm';assert not os.path.exists(p);assert f.Write(p,8);verify=Rhino.FileIO.File3dm.Read(p)
for sid in B['walls']:assert verify.Objects.FindId(System.Guid(sid)).Attributes.GetUserString('AIFloor')is not None
J['attributes_checkpoint']=J['path'];J['path']=p;B['path']=p;json.dump(J,open(R+'final-report.json','w'),ensure_ascii=False,indent=2);json.dump(B,open(R+'building-report.json','w'),ensure_ascii=False,indent=2);result={'path':p,'wall_attributes_verified':len(B['walls'])}
