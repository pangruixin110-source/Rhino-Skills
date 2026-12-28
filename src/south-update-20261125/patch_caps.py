import Rhino,System,json,os,collections
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';J=json.load(open(R+'final-report.json'));BR=json.load(open(R+'building-report.json'));rep=json.load(open(R+'wall-build-report.json'));assert not rep['failures'];f=Rhino.FileIO.File3dm.Read(J['path']);old={};oldids=[]
for sid in BR['walls']:
 o=f.Objects.FindId(System.Guid(sid));assert o is not None and doc.Objects.FindId(System.Guid(sid))is not None;a=o.Attributes;key=(a.GetUserString('AIFloor'),a.GetUserString('WallComponent'));old.setdefault(key,[]).append(sid);oldids.append(sid)
for sid in oldids:assert f.Objects.Delete(System.Guid(sid))
parts=Rhino.FileIO.File3dm.Read(R+'wall-parts.3dm');li=next(l.Index for l in f.Layers if l.FullPath=='AI建模::建-墙-砖');counts=collections.Counter();ids=[]
for o in parts.Objects:
 a=o.Attributes.Duplicate();a.LayerIndex=li;a.SetUserString('DoorDepthBasis','actual jamb sections100/200/300');a.SetUserString('CapMethod','explicit Inner loops; native cap area and full shell area verified');key=(a.GetUserString('AIFloor'),a.GetUserString('WallComponent'));i=counts[key];counts[key]+=1;b=o.Geometry.DuplicateBrep()
 if i<len(old.get(key,[])):
  sid=System.Guid(old[key][i]);a.ObjectId=sid;assert doc.Objects.Replace(sid,b);assert doc.Objects.ModifyAttributes(sid,a,True)
 else:sid=doc.Objects.AddBrep(b,a);assert sid!=System.Guid.Empty;a.ObjectId=sid
 f.Objects.AddBrep(b,a);ids.append(str(sid))
for key,ss in old.items():
 for sid in ss[counts[key]:]:assert doc.Objects.Delete(System.Guid(sid),True)
path=R+'20261125-教学楼墙门窗楼板及操场大台阶-第4次修改.3dm';assert not os.path.exists(path);assert f.Write(path,8);J['cap_diagnostic_checkpoint']=J['path'];J['path']=path;J['wall_ids']=ids;BR['path']=path;BR['walls']=ids;json.dump(J,open(R+'final-report.json','w'),ensure_ascii=False,indent=2);json.dump(BR,open(R+'building-report.json','w'),ensure_ascii=False,indent=2);doc.Views.Redraw();result={'path':path,'wall_solids':len(ids),'cap_method':'explicit holes; checked cap and shell area'}
