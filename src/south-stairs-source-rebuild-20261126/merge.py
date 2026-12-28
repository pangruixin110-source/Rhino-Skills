import Rhino,System,json,hashlib
from pathlib import Path
from System.Drawing import Color
G=Rhino.Geometry;W=Path('.//artifacts/south-stairs-source-rebuild-20261126');R=W.parent/'south-2f-raised-playground-20261126';oldreport=json.loads((R/'final-report.json').read_text());source=oldreport['path'];assert hashlib.sha256(Path(source).read_bytes()).hexdigest()=='bc35c44dbafe4b05e0a0e2f389a95f9f50e6d817b805d431365cbe6c8301da6f';F=Rhino.FileIO.File3dm.Read(source);O=Rhino.FileIO.File3dm.Read(source);removed=[r['id']for r in oldreport['added']if r['role']=='landscape_stair_surface'];assert len(removed)==5
for sid in removed:assert F.Objects.Delete(System.Guid(sid))
L={l.FullPath:l.Index for l in F.Layers};pi=L['AI建模'];p=Rhino.DocObjects.Layer();p.Id=System.Guid.NewGuid();p.Name='楼梯重建';p.ParentLayerId=F.Layers[pi].Id;p.Color=Color.FromArgb(170,170,175);F.Layers.Add(p)
for n,col in [('梯段',(168,170,175)),('侧板',(145,148,155)),('踏面饰面',(205,205,210)),('扶手',(150,155,160)),('扶手栏杆',(155,160,165))]:
 l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();l.Name=n;l.ParentLayerId=p.Id;l.Color=Color.FromArgb(*col);F.Layers.Add(l);L[n]=next(q.Index for q in F.Layers if q.Id==l.Id)
added=[]
for fn in ['楼梯及侧板踏面-复核件.3dm','扶手扫略-最终连贯件.3dm','GH栏杆-真实落脚-最终件.3dm']:
 P=Rhino.FileIO.File3dm.Read(str(W/fn))
 for o in P.Objects:
  a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');key=a.GetUserString('StairAssembly');layer={'stair_body':'梯段','stair_side_panel':'侧板','stair_tread_finish':'踏面饰面','stair_handrail':'扶手','stair_handrail_path':'扶手','stair_guardrail':'扶手栏杆'}[role];a.LayerIndex=L[layer];a.WireDensity=-1;a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer;a.SetUserString('AIRun','south-stairs-source-rebuild-20261126');a.SetUserString('MailUID','177');a.SetUserString('SourceCADMailUID','177');a.SetUserString('BuildingZone','Teaching');sid=F.Objects.Add(o.Geometry.Duplicate(),a);added.append({'id':str(sid),'role':role,'floor':a.GetUserString('AIFloor'),'key':key,'name':a.Name,'layer':'AI建模::楼梯重建::'+layer})
F.Strings.SetString('最新更新','20261126 楼梯完整试建：StairsGen源代码四普通梯适配，3F分岔CAD侧板修正，2F长梯及3F70踏面+10厚/下行鼻口10；侧板独立且底部开放；12连续原截面扶手及1087真实落脚GH竖杆；其他板坡墙建筑保持');path=W/'20261126-楼梯源码侧板鼻口及完整栏杆-第1次修改.3dm';assert not path.exists();assert F.Write(str(path),8);B=Rhino.FileIO.File3dm.Read(str(path));dest={str(o.Id):o for o in B.Objects};unchanged=0;personal=0;dorm=0
for o in O.Objects:
 sid=str(o.Id)
 if sid in removed:continue
 n=dest[sid];g=o.Geometry;h=n.Geometry
 if g.DataCRC(0)!=h.DataCRC(0):assert isinstance(g,G.InstanceReferenceGeometry)and g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,k]==h.Xform[i,k]for i in range(4)for k in range(4)),sid
 for k in ['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','WireDensity']:assert getattr(o.Attributes,k)==getattr(n.Attributes,k),(sid,k)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert {k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys}=={k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys};assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);unchanged+=1;lp=O.Layers[o.Attributes.LayerIndex].FullPath;personal+=lp.startswith('本人建模');dorm+=lp.startswith('AI建模::宿舍')
for l in O.Layers:assert l.DataCRC(0)==next(x for x in B.Layers if x.Id==l.Id).DataCRC(0)
J={'passed':True,'source':source,'path':str(path),'removed':removed,'added':added,'unchanged_objects':unchanged,'personal_unchanged':personal,'dorm_unchanged':dorm,'format':8,'host':str(Rhino.RhinoApp.Version),'source_compiled':True,'finish_count':70,'finish_thickness':10,'nose_projection':10,'nose_direction':'down-going front edge, user explicitly confirmed','rail_paths':12,'posts':1087,'open_bottom_retained':True,'source_core':'StairsGen1.4.0 core recompiled with CAD input and open-shell adapters'};(W/'final-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));print({k:v for k,v in J.items()if k not in ['added','removed']})
# Separate review copy contains exactly the new parts, retaining layer names.
for o in list(B.Objects):
 if str(o.Id)not in {r['id']for r in added}:B.Objects.Delete(o.Id)
assert B.Write(str(W/'20261126-楼梯侧板鼻口及栏杆-独立审阅件.3dm'),8)
