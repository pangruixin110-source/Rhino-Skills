import Rhino,System,json,hashlib
from pathlib import Path
from collections import defaultdict
from System.Drawing import Color
W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'baseline.json').read_text());Base=Rhino.FileIO.File3dm.Read(J['path']);F=Rhino.FileIO.File3dm.Read(J['path']);old={str(o.Attributes.ObjectId):o for o in Base.Objects};remove=set(json.loads((W/'slab-build-report.json').read_text())['remove_ids']);deleted=[]
for sid,o in old.items():
 a=o.Attributes;r=a.GetUserString('AIRole')or'';run=a.GetUserString('AIRun')or'';core=a.GetUserString('StairCore')or'';assembly=a.GetUserString('StairAssembly')or''
 if r=='raised_slab_closure'and a.GetUserString('AIFloor')=='2F':remove.add(sid)
 if 'south-stairs-source-rebuild-20261126'in run and(assembly=='middle'or assembly.startswith('middle-')or assembly=='grand'or assembly.startswith('grand-')):remove.add(sid)
 if core in ['landscape-1F','GF-EXTERIOR-GRAND']and('stair'in r):remove.add(sid)
baseline_layer_ids={sid:str(Base.AllLayers.FindIndex(o.Attributes.LayerIndex).Id)for sid,o in old.items()}
for sid in remove:
 o=old[sid];deleted.append({'id':sid,'name':o.Attributes.Name,'role':o.Attributes.GetUserString('AIRole'),'layer':F.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath});assert F.Objects.Delete(System.Guid(sid))
# Replace layer components to persist edits; preserveIDs and remap by layer GUID on readback.
body_parent_id=System.Guid(str(F.AllLayers.FindIndex(52).Id));repaired_layer_ids=[]
for layer_index in [47,48,49]:
 original=F.AllLayers.FindIndex(layer_index);lid=System.Guid(str(original.Id));modified=Rhino.DocObjects.Layer.FromJSON(original.ToJSON(Rhino.FileIO.SerializationOptions()));modified.ParentLayerId=body_parent_id;assert F.AllLayers.Delete(original);F.AllLayers.Add(modified);ni=F.AllLayers.FindId(lid).Index
 for o in F.Objects:
  if o.Attributes.LayerIndex==layer_index:o.Attributes.LayerIndex=ni
 repaired_layer_ids.append(str(lid))
def layer(path):
 found=next((l for l in F.Layers if l.FullPath==path),None)
 if found:return found.Index
 parent,name=path.rsplit('::',1);pi=layer(parent);parent_id=System.Guid(str(F.AllLayers.FindIndex(pi).Id));l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();new_id=System.Guid(str(l.Id));l.ParentLayerId=parent_id;l.Name=name;l.Color=Color.FromArgb(185,185,185);F.AllLayers.Add(l);saved=F.AllLayers.FindId(new_id);assert saved;return saved.Index
LM={'slab_solid_120':'AI建模::0-楼板线','raised_slab_closure':'AI建模::升板连接::封口墙','landscape_ramp':'AI建模::升板连接::坡道','stair_body':'AI建模::楼梯重建::楼梯::梯段','stair_solid':'AI建模::楼梯重建::楼梯::梯段','stair_side_panel':'AI建模::楼梯重建::楼梯::侧板','stair_tread_finish':'AI建模::楼梯重建::楼梯::踏面饰面','stair_handrail':'AI建模::楼梯重建::扶手','stair_guardrail':'AI建模::楼梯重建::扶手栏杆','stair_handrail_path':'AI建模::楼梯重建::扶手轨道参考'};groups=defaultdict(list);added=[]
for file in ['new-slabs.3dm','new-connections.3dm','new-stairs.3dm','扶手扫略-最终连贯件.3dm','GH栏杆-真实落脚-最终件.3dm']:
 P=Rhino.FileIO.File3dm.Read(str(W/file))
 for o in P.Objects:
  a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');assert role in LM,(file,role);a.LayerIndex=layer(LM[role]);a.RemoveFromAllGroups();a.WireDensity=-1;a.SetUserString('SourceCADMailUID','180');a.SetUserString('UpdateRevision','20261127 GF1F2F楼板及景观梯坡');g=o.Geometry.Duplicate();sid=str(a.ObjectId);assert sid not in old;actual=F.Objects.Add(g,a);assert str(actual)==sid;floor=a.GetUserString('AIFloor');key=a.GetUserString('StairAssembly')or a.GetUserString('StairCore')or a.Name
  if '-rail-'in key:key=key.split('-rail-')[0]
  category='楼梯'if role in ['stair_body','stair_solid','stair_side_panel','stair_tread_finish']else'扶手'if role=='stair_handrail'else'栏杆'if role=='stair_guardrail'else'楼板'if role=='slab_solid_120'else'坡道'if role=='landscape_ramp'else'封口墙'
  row={'id':sid,'name':a.Name,'role':role,'floor':floor,'key':key,'layer':LM[role]};added.append(row)
  if role!='stair_handrail_path':groups['南方某小学_'+floor+'_'+(floor+'封口'if category=='封口墙'else key)+'_'+category+'_20261127更新'].append(sid)
for name,ids in groups.items():
 idx=F.AllGroups.AddGroup();F.AllGroups.FindIndex(idx).Name=name
 for sid in ids:F.Objects.FindId(System.Guid(sid)).Attributes.AddToGroup(idx)
# A dedicated layer remains persistently hidden for construction paths.
li=layer(LM['stair_handrail_path']);F.AllLayers.FindIndex(li).IsVisible=False;F.AllLayers.FindIndex(li).SetPersistentVisibility(False)
F.Strings.SetString('最新更新','20261127 UID180的222.dwg；GF-4500/-3100，1F原标高，2F4800/5400；2F弧形梯、GF450/900大台阶及两侧150/300、3F450/900和小150/300；270短梯按确认保留；独立分组')
path=W/'20261127-GF升板弧形楼梯及楼板梯坡更新-第3次修改.3dm';assert not path.exists();assert F.Write(str(path),8);B=Rhino.FileIO.File3dm.Read(str(path));now={str(o.Attributes.ObjectId):o for o in B.Objects};assert set(now)==(set(old)-remove)|{r['id']for r in added};unchanged=0
for sid,o in old.items():
 if sid in remove:continue
 n=now[sid];assert n.Geometry.DataCRC(0)==o.Geometry.DataCRC(0),(sid,'CRC');assert str(B.AllLayers.FindIndex(n.Attributes.LayerIndex).Id)==baseline_layer_ids[sid];assert n.Attributes.Mode==o.Attributes.Mode;assert list(n.Attributes.GetGroupList()or[])==list(o.Attributes.GetGroupList()or[]);assert {k:n.Attributes.GetUserString(k)for k in n.Attributes.GetUserStrings().AllKeys}=={k:o.Attributes.GetUserString(k)for k in o.Attributes.GetUserStrings().AllKeys};unchanged+=1
for r in added:
 o=now[r['id']];assert o.Geometry.IsValid
 if r['role']=='stair_handrail_path':assert o.Attributes.Mode==Rhino.DocObjects.ObjectMode.Hidden
 else:assert o.Attributes.GroupCount==1
assert all(B.AllLayers.FindId(System.Guid(i)).ParentLayerId==body_parent_id for i in repaired_layer_ids);personal=[sid for sid,o in old.items()if Base.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath.startswith('本人建模')];dorm=[sid for sid,o in old.items()if'::宿舍'in Base.AllLayers.FindIndex(o.Attributes.LayerIndex).FullPath];assert not(remove&set(personal));assert not(remove&set(dorm))
report={'passed':True,'source':J['path'],'path':str(path),'source_sha256':J['sha256'],'source_mail_uid':180,'objects':len(now),'removed':deleted,'added':added,'unchanged_objects':unchanged,'personal_unchanged':len(personal),'dorm_unchanged':len(dorm),'groups':[{'name':n,'ids':ids,'count':len(ids)}for n,ids in groups.items()],'format':8,'host':str(Rhino.RhinoApp.Version),'kept_unchanged_cad_stairs':['2F-south270','2F-north270','2F-long150x300'],'kept_existing_2F_ramp':True,'repaired_layer_ids':repaired_layer_ids};(W/'final-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print({'file':str(path),'objects':len(now),'removed':len(remove),'added':len(added),'unchanged':unchanged,'personal':len(personal),'dorm':len(dorm),'groups':len(groups)})
