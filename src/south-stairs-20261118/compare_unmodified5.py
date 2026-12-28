import Rhino,json,System
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';J=json.load(open(R+'5f-build-report.json'));a=Rhino.FileIO.File3dm.Read(R+'邮件原件-只读备份.3dm');b=Rhino.FileIO.File3dm.Read(J['path']);look={str(o.Attributes.ObjectId):o for o in b.Objects};skip={x['id']for x in J['slab_changes']};diff=[];eq=[]
for o in a.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in skip:continue
 aa=o.Geometry;bb=look[sid].Geometry
 if aa.DataCRC(0)!=bb.DataCRC(0):
  if isinstance(aa,G.Brep)and isinstance(bb,G.Brep):
   aa=aa.DuplicateBrep();bb=bb.DuplicateBrep()
   for g in [aa,bb]:
    for f in g.Faces:
     f.SetMesh(G.MeshType.Render,None);f.SetMesh(G.MeshType.Analysis,None);f.SetMesh(G.MeshType.Preview,None)
   eq.append((sid,aa.DataCRC(0)==bb.DataCRC(0)))
  else:diff.append({'id':sid,'type':str(aa.GetType())})
result={'cleared_mesh_equal':eq,'other_differences':diff,'isduplicate_doc':str(G.Brep.IsDuplicate.__doc__)};json.dump(result,open(R+'unmodified5-mesh-check.json','w'),indent=2)
