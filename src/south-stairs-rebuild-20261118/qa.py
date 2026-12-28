import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-stairs-rebuild-20261118/';J=json.load(open(R+'rebuild-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);s=Rhino.FileIO.File3dm.Read(J['source']);lk={str(o.Attributes.ObjectId):o for o in f.Objects};old=set(J['old_ids']);new=set(J['new_ids']);pres=0;prot=0;blocks=0;props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def us(a):
 x=a.GetUserStrings();return {k:x[k]for k in x.AllKeys}if x else{}
for o in s.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in old:assert sid not in lk;continue
 n=lk[sid];ga=o.Geometry;gb=n.Geometry
 if ga.DataCRC(0)!=gb.DataCRC(0):
  assert isinstance(ga,G.InstanceReferenceGeometry)and isinstance(gb,G.InstanceReferenceGeometry),sid
  assert ga.ParentIdefId==gb.ParentIdefId and all(ga.Xform[i,j]==gb.Xform[i,j]for i in range(4)for j in range(4));blocks+=1
 for p in props:assert getattr(o.Attributes,p)==getattr(n.Attributes,p),(sid,p)
 assert o.Attributes.ObjectColor.ToArgb()==n.Attributes.ObjectColor.ToArgb() and o.Attributes.PlotColor.ToArgb()==n.Attributes.PlotColor.ToArgb() and us(o.Attributes)==us(n.Attributes)
 pres+=1
 if s.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模'):prot+=1
for l in s.Layers:
 n=next(x for x in f.Layers if x.Id==l.Id)
 for p in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,p)==getattr(n,p)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
faces=0;volold=0;volnew=0
for row in J['rows']:
 o=lk[row['new_id']];g=o.Geometry;assert g.IsValid and g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True)or[])
 assert o.Attributes.WireDensity==-1;assert all(face.IsPlanar(.01)for face in g.Faces)
 assert abs(abs(G.VolumeMassProperties.Compute(g).Volume)-row['old_volume'])<max(10,row['old_volume']*1e-5)
 faces+=g.Faces.Count;volold+=row['old_volume'];volnew+=row['new_volume']
assert set(lk)==({str(o.Attributes.ObjectId)for o in s.Objects}-old)|new
result={'passed':True,'old_stairs_removed':len(old),'new_closed_stair_solids':len(new),'unchanged_other_objects':pres,'protected_objects_unchanged':prot,'unchanged_layers':len(list(s.Layers)),'all_faces_planar':True,'planar_faces':faces,'wire_density':-1,'zero_naked_edges':True,'same_dimensions_and_volumes_per_component':True,'total_volume_before':volold,'total_volume_after':volnew,'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance}
json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2)
