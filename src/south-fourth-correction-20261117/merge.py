import Rhino,System,json,math
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-fourth-correction-20261117/';qa=json.load(open(r+'parts-qa.json'));assert not qa['invalid_or_dimension'] and not qa['slab_volume_errors'] and not qa['failed_samples'];assert doc.RuntimeSerialNumber==268435458
replace=json.load(open(r+'replace-plan.json'));base=json.load(open(r+'baseline-objects.json'));run='south-fourth-correction-20261117';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
assert not any(o.Attributes.GetUserString('AIRun')==run for o in doc.Objects.GetObjectList(settings))
for oid in replace['ids']:assert doc.Objects.FindId(System.Guid(oid)) is not None
parts=Rhino.FileIO.File3dm.Read(r+'verified-update-parts.3dm');created=[];defs=[]
for o in parts.Objects:
 a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');floor=a.GetUserString('AIFloor');source=a.GetUserString('TargetSourceLayer');target=next(l for l in doc.Layers if not l.IsDeleted and l.FullPath=='AI建模::'+floor+'::'+source);a.LayerIndex=target.Index
 if role in ['door_plane','window_plane']:
  start=G.Point3d(*json.loads(a.GetUserString('BlockStart')));end=G.Point3d(*json.loads(a.GetUserString('BlockEnd')));height=float(a.GetUserString('BlockHeight'));width=start.DistanceTo(end);nom=round(width);assert nom>0
  name=('门' if role=='door_plane' else '窗')+'_W'+str(nom)+'_H'+str(round(height));idef=doc.InstanceDefinitions.Find(name)
  if idef is None:
   geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,height)).ToBrep();da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=doc.InstanceDefinitions.Add(name,'南方某小学门窗; mm; 20261117',G.Point3d.Origin,[geo],[da]);assert idx>=0;idef=doc.InstanceDefinitions[idx];defs.append(str(idef.Id))
  u=end-start;u.Unitize();v=G.Vector3d(-u.Y,u.X,0);xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=v.X;xf.M11=v.Y;xf.M03=start.X;xf.M13=start.Y;xf.M23=start.Z;a.SetUserString('BlockName',name);a.SetUserString('Width',str(width));a.SetUserString('Height',str(height));oid=doc.Objects.AddInstanceObject(idef.Index,xf,a)
 else:oid=doc.Objects.AddBrep(o.Geometry.DuplicateBrep(),a)
 assert oid!=System.Guid.Empty;created.append(str(oid))
json.dump({'created_ids':created,'removed_ids':replace['ids'],'new_definitions':defs,'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in parts.Objects))},open(r+'merge-journal.json','w'),ensure_ascii=False,indent=2)
for oid in replace['ids']:
 guid=System.Guid(oid);ob=doc.Objects.FindId(guid)
 if ob.IsHidden:doc.Objects.Show(guid,True)
 if ob.IsLocked:doc.Objects.Unlock(guid,True)
 assert doc.Objects.Delete(guid,True),'Could not delete '+oid
unmodified=[];unexpected=[];removed=set(replace['ids'])
for b in base:
 if b['id'] in removed:continue
 ob=doc.Objects.FindId(System.Guid(b['id']))
 if ob is None or ob.IsDeleted:unexpected.append({'id':b['id'],'kind':'missing'});continue
 if ob.Geometry.DataCRC(0)!=b['crc'] or doc.Layers[ob.Attributes.LayerIndex].FullPath!=b['layer']:unexpected.append({'id':b['id'],'kind':'geometry/layer'})
 unmodified.append(b['id'])
assert not unexpected,str(unexpected[:10]);doc.Strings.SetString('最新更新','20261117 邮件UID165；仅门窗墙楼板；宿舍独立3600层高，6F按5F标准层补齐；原参考与立面保留')
report={'added':len(created),'removed':len(removed),'preserved_objects':len(unmodified),'unexpected':unexpected,'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in parts.Objects))};json.dump(report,open(r+'merge-report.json','w'),ensure_ascii=False,indent=2);doc.Views.Redraw();result=report
