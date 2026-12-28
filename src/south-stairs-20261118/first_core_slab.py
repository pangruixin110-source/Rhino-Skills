import Rhino,System,json,os
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';src=R+'邮件原件-只读备份.3dm';f=Rhino.FileIO.File3dm.Read(src);j=json.load(open(R+'gf-core-built.json'));layer=next(l for l in doc.Layers if not l.IsDeleted and l.FullPath=='AI建模::建-楼梯');nl=Rhino.DocObjects.Layer();nl.Name=layer.Name;nl.ParentLayerId=layer.ParentLayerId;nl.Id=layer.Id;nl.Color=layer.Color;f.Layers.Add(nl);li=next(l.Index for l in f.Layers if l.Id==nl.Id)
for sid in j['created_ids']:
 o=doc.Objects.FindId(System.Guid(sid));a=o.Attributes.Duplicate();a.LayerIndex=li;f.Objects.Add(o.Geometry,a)
cut=G.BoundingBox(G.Point3d(21647.9,41800,-1000),G.Point3d(24647.9,44660,1000)).ToBrep();removed=[];changes=[]
for o in list(f.Objects):
 a=o.Attributes;role=a.GetUserString('AIRole')
 if a.GetUserString('AIFloor')!='1F' or role not in ['slab_finish_200','slab_structure_100']:continue
 g=o.Geometry
 bb=g.GetBoundingBox(True)
 if bb.Max.X<21647.9 or bb.Min.X>24647.9 or bb.Max.Y<41800 or bb.Min.Y>44660:continue
 gg=g.DuplicateBrep()
 if gg.SolidOrientation==G.BrepSolidOrientation.Inward:gg.Flip()
 res=G.Brep.CreateBooleanDifference(gg,cut,.01);assert res and all(b.IsValid and b.IsSolid for b in res)
 before=G.VolumeMassProperties.Compute(gg).Volume;after=sum(G.VolumeMassProperties.Compute(b).Volume for b in res);expected=3000*2860*(200 if role=='slab_finish_200' else 100);assert abs(before-after-expected)<expected*.0001,(before-after,expected)
 sid=str(a.ObjectId);a=a.Duplicate();assert f.Objects.Delete(a.ObjectId)
 for i,b in enumerate(res):
  aa=a.Duplicate()
  if i:aa.ObjectId=System.Guid.NewGuid()
  f.Objects.Add(b,aa)
 changes.append({'id':sid,'role':role,'removed_volume':before-after,'expected':expected})
assert len(changes)==2
p=R+'20261118-楼梯建模-过程检查点02.3dm';assert not os.path.exists(p);assert f.Write(p,8)
v=Rhino.FileIO.File3dm.Read(p);control=Rhino.FileIO.File3dm.Read(R+'邮件原件序列化核验副本.3dm');lookup={str(o.Attributes.ObjectId):o for o in v.Objects};changedids={x['id'] for x in changes};bad=[]
for o in control.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid not in changedids and lookup[sid].Geometry.DataCRC(0)!=o.Geometry.DataCRC(0):bad.append(sid)
assert not bad,bad[:5]
result={'path':p,'stair_solids':3,'slab_changes':changes,'untouched_geometry':len(list(control.Objects))-2,'protected_geometry_unchanged':True,'full_task_complete':False};json.dump(result,open(R+'first-core-slab.json','w'),ensure_ascii=False,indent=2)
