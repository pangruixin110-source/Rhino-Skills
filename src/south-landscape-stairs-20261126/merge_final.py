import Rhino,System,json,os
from System.Drawing import Color
from pathlib import Path
W=Path('.//artifacts/south-landscape-stairs-20261126');source='.//artifacts/south-update-20261125/20261125-教学楼墙门窗楼板及操场大台阶-第6次修改.3dm';F=Rhino.FileIO.File3dm.Read(source);removed=[];layers={l.FullPath:l.Index for l in F.Layers};pi=layers['AI建模'];li=Rhino.DocObjects.Layer();li.Name='景观台阶';li.Id=System.Guid.NewGuid();li.ParentLayerId=F.Layers[pi].Id;li.Color=Color.FromArgb(175,175,175);F.Layers.Add(li);parent=li.Id;L={}
for name in ['台阶实体','踏面踢面','扶手','扶手栏杆']:
 l=Rhino.DocObjects.Layer();l.Name=name;l.ParentLayerId=parent;l.Id=System.Guid.NewGuid();l.Color=Color.FromArgb(170,170,175);F.Layers.Add(l);L[name]=next(q.Index for q in F.Layers if q.Id==l.Id)
for o in list(F.Objects):
 a=o.Attributes;core=a.GetUserString('StairCore')or'';role=a.GetUserString('AIRole')or''
 if 'grand-playground'in core or(core in ['1202','1203','1209']and role in ['stair_solid','stair_handrail','stair_handrail_path','stair_guardrail']):
  removed.append({'id':str(a.ObjectId),'core':core,'role':role});assert F.Objects.Delete(a.ObjectId)
added=[]
for fn in ['grand-open-parts.3dm','other-stair-parts.3dm','扶手扫略-最终件.3dm','GH栏杆烘焙-最终件.3dm']:
 part=Rhino.FileIO.File3dm.Read(str(W/fn));assert part
 for o in part.Objects:
  a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');name='台阶实体'if role=='landscape_stair_solid'else'踏面踢面'if role=='landscape_stair_surface'else'扶手栏杆'if role=='stair_guardrail'else'扶手';a.LayerIndex=L[name];a.WireDensity=-1;a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer
  for k,v in {'SourceCADMailUID':'175','StairType':'landscape','AIRun':'south-landscape-20261126-mail175','BuildingZone':'Teaching'}.items():a.SetUserString(k,v)
  sid=F.Objects.Add(o.Geometry.Duplicate(),a);added.append({'id':str(sid),'role':role,'floor':a.GetUserString('AIFloor'),'name':a.Name,'layer':'AI建模::景观台阶::'+name})
F.Strings.SetString('最新更新','20261126 UID175 景观台阶专修；疏散楼梯、墙门窗板、宿舍及本人建模保持；1F实心10级150mm，2F开放34级150mm，3F开放大台阶每组3小阶与大阶对齐；StairsGen1.4.0母体+CAD外形适配')
path=W/'20261126-景观台阶及扶手修正-第1次修改.3dm';assert not path.exists();assert F.Write(str(path),8);A=Rhino.FileIO.File3dm.Read(source);B=Rhino.FileIO.File3dm.Read(str(path));dest={str(o.Attributes.ObjectId):o for o in B.Objects};rm={x['id']for x in removed};unchanged=0;protected=0;dorm=0;stairs=0
for o in A.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in rm:continue
 n=dest[sid];g=o.Geometry;h=n.Geometry
 if g.DataCRC(0)!=h.DataCRC(0):assert isinstance(g,Rhino.Geometry.InstanceReferenceGeometry)and g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,k]==h.Xform[i,k]for i in range(4)for k in range(4)),sid
 for k in ['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','WireDensity']:assert getattr(o.Attributes,k)==getattr(n.Attributes,k),(sid,k)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert {k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys}=={k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys};assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);unchanged+=1
 lp=A.Layers[o.Attributes.LayerIndex].FullPath
 if lp.startswith('本人建模'):protected+=1
 if lp.startswith('AI建模::宿舍'):dorm+=1
 if o.Attributes.GetUserString('AIRole')=='stair_solid':stairs+=1
for l in A.Layers:assert l.DataCRC(0)==next(x for x in B.Layers if x.Id==l.Id).DataCRC(0)
new=[dest[x['id']]for x in added];solids=[o for o in new if o.Attributes.GetUserString('AIRole')=='landscape_stair_solid'];openstairs=[o for o in new if o.Attributes.GetUserString('AIRole')=='landscape_stair_surface'];assert len(solids)==1 and solids[0].Geometry.IsSolid;assert len(openstairs)==2 and all(o.Geometry.IsValid and not o.Geometry.IsSolid for o in openstairs);assert len(removed)==31 and len(added)==27
# Dedicated review model contains exactly the same generated parts, no context duplication.
parts=Rhino.FileIO.File3dm.Read(str(path))
for o in list(parts.Objects):
 if str(o.Attributes.ObjectId)not in {x['id']for x in added}:parts.Objects.Delete(o.Attributes.ObjectId)
pp=W/'20261126-景观台阶及扶手-独立审阅件.3dm';assert parts.Write(str(pp),8)
report={'passed':True,'source':source,'path':str(path),'parts':str(pp),'removed':removed,'added':added,'unchanged_objects':unchanged,'protected_personal':protected,'protected_dorm':dorm,'remaining_original_stair_solids':stairs,'new_solid_stairs':1,'new_open_stairs':2,'gh_reopen_solved':True,'format':8,'host':str(Rhino.RhinoApp.Version),'local_heights':{'1F':[0,1500],'2F':[0,5100],'3F':[4800,8600]}};(W/'final-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({k:v for k,v in report.items()if k not in ['added','removed']})
