import Rhino,System,json
from pathlib import Path
from System.Drawing import Color
G=Rhino.Geometry;W=Path('.//artifacts/south-2f-raised-playground-20261126');source=W/'20261125-建模立面（加窗加楼梯）.3dm';F=Rhino.FileIO.File3dm.Read(str(source));O=Rhino.FileIO.File3dm.Read(str(source));sl=json.loads((W/'slab-build-report.json').read_text());oldid=System.Guid(sl['old_id']);assert F.Objects.Delete(oldid);dx=json.loads((W/'alignment.json').read_text())['dx'];L={l.FullPath:l.Index for l in F.Layers};pi=L['AI建模'];p=Rhino.DocObjects.Layer();p.Name='升板连接';p.ParentLayerId=F.Layers[pi].Id;p.Id=System.Guid.NewGuid();p.Color=Color.FromArgb(170,170,175);F.Layers.Add(p)
for n in ['楼梯','坡道','封口墙']:
 l=Rhino.DocObjects.Layer();l.Name=n;l.ParentLayerId=p.Id;l.Id=System.Guid.NewGuid();l.Color=Color.FromArgb(175,175,180);F.Layers.Add(l);L['AI建模::升板连接::'+n]=next(q.Index for q in F.Layers if q.Id==l.Id)
added=[];changed=[]
for fn in ['2F-new-slabs.3dm','2F-final-connections.3dm','3F-new-parts.3dm']:
 P=Rhino.FileIO.File3dm.Read(str(W/fn))
 for o in P.Objects:
  a=o.Attributes.Duplicate();g=o.Geometry.Duplicate();role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor')
  if fn=='2F-new-slabs.3dm':a.LayerIndex=L['AI建模::0-楼板线']
  elif fn=='3F-new-parts.3dm':a.LayerIndex=L['AI建模::景观台阶::踏面踢面'];g.Transform(G.Transform.Translation(dx,0,0))
  else:a.LayerIndex=L['AI建模::升板连接::'+('封口墙'if role=='raised_slab_closure'else'坡道'if role=='landscape_ramp'else'楼梯')]
  a.SetUserString('SourceCADMailUID','177');a.SetUserString('AIRun','south-raised-playground-20261126');sid=F.Objects.Add(g,a);added.append({'id':str(sid),'role':role,'floor':fl,'name':a.Name,'layer':F.Layers[a.LayerIndex].FullPath})
for o in list(F.Objects):
 if F.Layers[o.Attributes.LayerIndex].FullPath not in ['AI建模::跑道','AI建模::运动场草坪','AI建模::跑道线']:continue
 g=o.Geometry.Duplicate();g.Transform(G.Transform.Translation(0,0,600));a=o.Attributes.Duplicate();a.SetUserString('RaisedWithPlayground','20261126 +600mm, user confirmed');assert F.Objects.Delete(o.Id);assert F.Objects.Add(g,a)==a.ObjectId;changed.append(str(a.ObjectId))
assert len(changed)==7,len(changed)
F.Strings.SetString('最新更新','20261126 UID177邮件原模型为唯一基准，2F左4800/操场5400，板厚120及原楼梯孔保留，共边封口墙、三处270踏面短梯、6000长坡道、南侧36高差长梯、3F新CAD160/480舞台6200；经用户同意7个操场表面对象+600；其余保持')
path=W/'20261126-二层升板楼梯坡道及三层大台阶-第1次修改.3dm';assert not path.exists();assert F.Write(str(path),8);B=Rhino.FileIO.File3dm.Read(str(path));dest={str(o.Id):o for o in B.Objects};unchanged=0;personal=0;dorm=0;changedset=set(changed+[sl['old_id']])
for o in O.Objects:
 sid=str(o.Id)
 if sid in changedset:continue
 n=dest[sid];g=o.Geometry;h=n.Geometry
 if g.DataCRC(0)!=h.DataCRC(0):assert isinstance(g,G.InstanceReferenceGeometry)and g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,k]==h.Xform[i,k]for i in range(4)for k in range(4)),sid
 for k in ['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','WireDensity']:assert getattr(o.Attributes,k)==getattr(n.Attributes,k),(sid,k)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert {k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys}=={k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys};assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);unchanged+=1;lp=O.Layers[o.Attributes.LayerIndex].FullPath;personal+=lp.startswith('本人建模');dorm+=lp.startswith('AI建模::宿舍')
for l in O.Layers:assert l.DataCRC(0)==next(x for x in B.Layers if x.Id==l.Id).DataCRC(0)
J={'passed':True,'source':str(source),'source_sha256':json.loads((W/'source-model.json').read_text())['sha256'],'mail_uid':177,'path':str(path),'removed':[sl['old_id']],'added':added,'translated_playground':changed,'unchanged_objects':unchanged,'personal_unchanged':personal,'dorm_unchanged':dorm,'format':8,'host':str(Rhino.RhinoApp.Version),'parameters':{'2Fleft':4800,'playground':5400,'slab_thickness':120,'short_stair_riser':150,'short_tread':270,'ramp_slope':.1,'long_stair_rises':36,'long_upper':5400,'grand_riser':160,'grand_seat_riser':480,'grand_stage':6200}};(W/'final-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({k:v for k,v in J.items()if k not in ['added','translated_playground']})
