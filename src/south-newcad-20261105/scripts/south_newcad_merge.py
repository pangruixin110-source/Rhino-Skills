import Rhino,System,json,math,re
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';run='south-newcad-20261105';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
assert doc.Path and doc.Path.endswith('20261105-多层建模-第2次修改.3dm')
objs=list(doc.Objects.GetObjectList(settings));assert not any(o.Attributes.GetUserString('AIRun')==run for o in objs)
baseline=[{'id':str(o.Id),'crc':o.Geometry.DataCRC(0),'layer':o.Attributes.LayerIndex,'hidden':o.IsHidden,'role':o.Attributes.GetUserString('AIRole'),'floor':o.Attributes.GetUserString('AIFloor')} for o in objs];json.dump(baseline,open(r+'merge-baseline.json','w'))
removed=[o.Id for o in objs if o.Attributes.GetUserString('AIFloor') in ['1F','2F','3F','4F','5F','6F'] and o.Attributes.GetUserString('AIRole') in ['slab_finish_200','slab_structure_100','site_infill']]
if len(removed)!=21:raise Exception('Unexpected floor replacement count '+str(len(removed)))
parts=Rhino.FileIO.File3dm.Read(r+'newcad-update-parts.3dm');items=list(parts.Objects)
if len(items)!=279 or any(not o.Geometry.IsValid for o in items):raise Exception('Invalid update parts')
created=[]
for item in items:
 a=item.Attributes.Duplicate();role=a.GetUserString('AIRole');f=a.GetUserString('AIFloor');name=a.GetUserString('TargetSourceLayer');target=next(l for l in doc.Layers if l.FullPath=='AI建模::'+f+'::'+name);a.LayerIndex=target.Index;a.SetUserString('AIRevision','3')
 a.SetUserString('SourceCADPath','.//南方某小学/完整参考备份/20261105-新CAD-UID156/20261023-南方某小学-平面图(无景观）_t3_t3_t3.dwg');a.SetUserString('SourceCADMailUID','156')
 if role in ['door_plane','window_plane']:
  aa=json.loads(a.GetUserString('BlockStart'));bb=json.loads(a.GetUserString('BlockEnd'));start=G.Point3d(*aa);end=G.Point3d(*bb);height=float(a.GetUserString('BlockHeight'));width=start.DistanceTo(end);nom=round(width);bname=('门' if role=='door_plane' else '窗')+'_W'+str(nom)+'_H'+str(int(round(height)));idef=doc.InstanceDefinitions.Find(bname)
  if idef is None:
   geo=G.Surface.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(nom,0,0)),G.Vector3d(0,0,height)).ToBrep();da=Rhino.DocObjects.ObjectAttributes();da.LayerIndex=0;da.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent;idx=doc.InstanceDefinitions.Add(bname,'南方某小学 '+bname+'; surface only; dimensions mm',G.Point3d.Origin,[geo],[da])
   if idx<0:raise Exception('Block definition failed')
   idef=doc.InstanceDefinitions[idx]
  u=end-start;u.Unitize();v=G.Vector3d(-u.Y,u.X,0);xf=G.Transform.Identity;xf.M00=u.X*width/nom;xf.M10=u.Y*width/nom;xf.M01=v.X;xf.M11=v.Y;xf.M03=start.X;xf.M13=start.Y;xf.M23=start.Z;a.SetUserString('BlockName',bname);a.SetUserString('Width',str(width));a.SetUserString('Height',str(height));oid=doc.Objects.AddInstanceObject(idef.Index,xf,a)
 else:oid=doc.Objects.AddBrep(item.Geometry.DuplicateBrep(),a)
 if oid==System.Guid.Empty:raise Exception('Add update failed '+role)
 actual=doc.Objects.FindId(oid)
 if not actual.Geometry.IsValid:raise Exception('Added geometry invalid')
 created.append(str(oid))
# Delete only superseded plate and site objects after all replacements have been added successfully.
for oid in removed:
 doc.Objects.Show(oid,True)
 if not doc.Objects.Delete(oid,True):raise Exception('Failed deleting superseded floor '+str(oid))
doc.Strings.SetString('最新CAD','20261105 邮件UID156; SHA256 05e54d5c8b5950241c3a3fb1039484b9c9e0c1de9cde58c7e91bb8ffef4831ea; 原嵌入CAD参考保留，新图随成果归档')
report={'added':len(created),'removed_superseded_floor_site':len(removed),'created_ids':created,'removed_ids':[str(x) for x in removed],'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in items))};json.dump(report,open(r+'merge-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in report.items() if k not in ['created_ids','removed_ids']};doc.Views.Redraw()
