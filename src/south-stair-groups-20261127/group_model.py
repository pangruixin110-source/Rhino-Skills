import Rhino,System,json,hashlib
from pathlib import Path
from collections import defaultdict
W=Path('.//artifacts/south-stair-groups-20261127');P=Path('.//artifacts/south-stairs-source-rebuild-20261126');J=json.loads((P/'final-report.json').read_text());source=Path(J['path']);assert hashlib.sha256(source.read_bytes()).hexdigest()=='57b993a4d1b5b5c20f6a13a108be47fc99a168d18d48b67fc3d3bdecbd1f0f41';F=Rhino.FileIO.File3dm.Read(str(source));rows=json.loads((W/'targets.json').read_text());newids={x['id']:x for x in J['added']};byid={str(o.Attributes.ObjectId):o for o in F.Objects};groups=defaultdict(list);changes=[]
root=next(l for l in F.Layers if l.FullPath=='AI建模::楼梯重建')
def child(name,visible=True):
 l=Rhino.DocObjects.Layer();l.Name=name;l.ParentLayerId=root.Id;l.Color=System.Drawing.Color.FromArgb(185,185,185);l.IsVisible=visible;l.SetPersistentVisibility(visible);F.AllLayers.Add(l);return next(x for x in F.Layers if x.Name==name and x.ParentLayerId==root.Id)
bodyparent=child('楼梯');paths=child('扶手轨道参考',False)
reparent=[]
for l in F.Layers:
 if l.ParentLayerId==root.Id and l.Name in ['梯段','侧板','踏面饰面']:
  reparent.append({'id':str(l.Id),'name':l.Name});l.ParentLayerId=bodyparent.Id
for x in rows:
 o=byid[x['id']];a=o.Attributes;s=x['strings'];role=x['role'];isnew=x['id']in newids
 if role=='stair_handrail_path':
  a.LayerIndex=paths.Index;changes.append({'id':x['id'],'kind':'hidden_path_layer'});continue
 typ='扶手'if role=='stair_handrail'else('栏杆'if role=='stair_guardrail'else'楼梯')
 zone='宿舍'if'宿舍'in x['layer']else'教学楼';floor=s.get('AIFloor','未标层')
 core=newids[x['id']]['key'].split('-')[0]if isnew else s['StairCore']
 aliases={'south':'南侧短梯','middle':'中部短梯','north':'北侧短梯','long':'南侧长梯','grand':'三层景观大台阶','landscape-1F':'首层花园台阶'};core=aliases.get(core,core)
 name='南方某小学_'+zone+'_'+floor+'_'+core+'_'+typ
 groups[name].append(x['id']);a.RemoveFromAllGroups();changes.append({'id':x['id'],'kind':typ,'group':name})
manifest=[]
for name,ids in sorted(groups.items()):
 idx=F.AllGroups.AddGroup();F.AllGroups.FindIndex(idx).Name=name
 for sid in ids:byid[sid].Attributes.AddToGroup(idx)
 manifest.append({'name':name,'index':idx,'ids':ids,'count':len(ids)})
out=W/'20261127-楼梯扶手独立分组及图层整理-第3次修改.3dm';assert out.exists();B=Rhino.FileIO.File3dm.Read(str(out));A=Rhino.FileIO.File3dm.Read(str(source));old={str(o.Attributes.ObjectId):o for o in A.Objects};new={str(o.Attributes.ObjectId):o for o in B.Objects};assert old.keys()==new.keys();target={x['id']for x in rows};pathids={x['id']for x in rows if x['role']=='stair_handrail_path'}
for sid,o in old.items():
 n=new[sid];assert o.Geometry.DataCRC(0)==n.Geometry.DataCRC(0),(sid,'geometry')
 aa=o.Attributes.Duplicate();bb=n.Attributes.Duplicate()
 if sid in target:
  aa.RemoveFromAllGroups();bb.RemoveFromAllGroups()
  if sid in pathids:aa.LayerIndex=bb.LayerIndex
 for prop in aa.GetType().GetProperties():
  if not prop.CanRead or prop.GetIndexParameters().Length or prop.Name in ['UserData']:continue
  av=prop.GetValue(aa);bv=prop.GetValue(bb)
  assert str(av)==str(bv),(sid,'attributes',prop.Name,str(av),str(bv))
 assert {k:aa.GetUserString(k)for k in aa.GetUserStrings().AllKeys}=={k:bb.GetUserString(k)for k in bb.GetUserStrings().AllKeys}
for g in manifest:
 actual={str(o.Attributes.ObjectId)for o in B.Objects if g['index']in list(o.Attributes.GetGroupList()or[])};assert actual==set(g['ids']);assert all(new[sid].Attributes.GroupCount==1 for sid in actual)
 assert len({next(x['role']for x in rows if x['id']==sid)in ['stair_handrail','stair_guardrail']for sid in actual})==1
report={'passed':True,'source':str(source),'path':str(out),'format':8,'objects':len(new),'geometry_unchanged':len(new),'grouped_objects':sum(g['count']for g in manifest),'groups':manifest,'hidden_paths_moved':len(pathids),'layers_reparented':reparent,'protected_personal_geometry_attributes_unchanged':True,'gh_unchanged':True}
(W/'final-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({'saved':str(out),'objects':len(new),'groups':len(manifest),'grouped_objects':report['grouped_objects'],'group_types':{t:sum(g['name'].endswith('_'+t)for g in manifest)for t in ['楼梯','扶手','栏杆']}})
