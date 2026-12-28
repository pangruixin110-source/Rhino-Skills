import Rhino,json
G=Rhino.Geometry;W='.//artifacts/south-windows-20261125/';J=json.load(open(W+'build-report.json'));a=Rhino.FileIO.File3dm.Read(J['checkpoint']);b=Rhino.FileIO.File3dm.Read(J['full']);lu={str(o.Attributes.ObjectId):o for o in b.Objects};count=0
props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
for o in a.Objects:
 sid=str(o.Attributes.ObjectId);n=lu[sid];g=o.Geometry;h=n.Geometry
 if g.DataCRC(0)!=h.DataCRC(0):assert isinstance(g,G.InstanceReferenceGeometry)and isinstance(h,G.InstanceReferenceGeometry)and g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,k]==h.Xform[i,k]for i in range(4)for k in range(4))
 for k in props:assert getattr(o.Attributes,k)==getattr(n.Attributes,k)
 u=o.Attributes.GetUserStrings();v=n.Attributes.GetUserStrings();assert {k:u[k]for k in u.AllKeys}=={k:v[k]for k in v.AllKeys};assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb();assert list(o.Attributes.GetGroupList()or[])==list(n.Attributes.GetGroupList()or[]);count+=1
assert count==len(lu)
for l in a.Layers:assert l.DataCRC(0)==next(k for k in b.Layers if k.Id==l.Id).DataCRC(0)
Q=json.load(open(W+'qa-report.json'));Q.update(final_saved_reopen_equal_to_validated_checkpoint=True,final_objects_checked=count,final_model=J['full']);json.dump(Q,open(W+'qa-report.json','w'),ensure_ascii=False,indent=2);result={'passed':True,'final_objects_checked':count,'geometry_and_attributes_equal':True,'view_count':b.Views.Count}
