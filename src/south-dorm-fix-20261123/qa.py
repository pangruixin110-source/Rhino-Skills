import Rhino,System,json,collections
G=Rhino.Geometry;W='.//artifacts/south-dorm-fix-20261123/';R='.//artifacts/south-dorm-20261123/';J=json.load(open(W+'build-report.json'));P=json.load(open(R+'wall-plan.json'));base=Rhino.FileIO.File3dm.Read(W+'base.3dm');f=Rhino.FileIO.File3dm.Read(J['full']);lu={str(o.Attributes.ObjectId):o for o in f.Objects};changed={r['id']:r for r in J['changed_attributes']};wallids=set(J['walls']);new=set(r['id']for r in J['added']);same=0;protected=0;stairs=0
props=['Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def attrs(a):
 u=a.GetUserStrings();return {'props':[str(getattr(a,k))for k in props],'users':{k:u[k]for k in u.AllKeys},'color':a.ObjectColor.ToArgb(),'groups':list(a.GetGroupList()or[])}
for o in base.Objects:
 sid=str(o.Attributes.ObjectId);assert sid in lu;q=lu[sid]
 if sid not in wallids:
  if o.Geometry.DataCRC(0)!=q.Geometry.DataCRC(0):assert isinstance(o.Geometry,G.InstanceReferenceGeometry)and isinstance(q.Geometry,G.InstanceReferenceGeometry)and o.Geometry.ParentIdefId==q.Geometry.ParentIdefId and all(o.Geometry.Xform[i,k]==q.Geometry.Xform[i,k]for i in range(4)for k in range(4)),(sid,'geometry')
  same+=1
 if sid not in changed:
  assert base.Layers[o.Attributes.LayerIndex].Id==f.Layers[q.Attributes.LayerIndex].Id,(sid,'layer identity')
  assert attrs(o.Attributes)==attrs(q.Attributes),(sid,'attributes')
 elif sid not in wallids:
  a=q.Attributes.Duplicate();assert attrs(a)==attrs(o.Attributes),(sid,'layer-only');assert f.Layers[a.LayerIndex].FullPath==changed[sid]['layer']
 if base.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模'):protected+=1
 if o.Attributes.GetUserString('AIRole')=='stair_solid':stairs+=1
for l in base.Layers:
 n=next(ll for ll in f.Layers if ll.Id==l.Id)
 for k in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,k)==getattr(n,k),('old layer changed',l.Name,k)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
assert set(lu)==set(str(o.Attributes.ObjectId)for o in base.Objects)|new
walls=[]
for sid in wallids:
 o=lu[sid];b=o.Geometry;assert b.IsValid and b.IsSolid and all(ff.IsPlanar(.01)for ff in b.Faces);assert not len(b.DuplicateNakedEdgeCurves(True,True)or[]);v=abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume);assert abs(v-P['expected_wall_volume'])<P['expected_wall_volume']*1e-6;walls.append({'id':sid,'floor':o.Attributes.GetUserString('AIFloor'),'faces':b.Faces.Count,'volume':v,'solid':True,'all_faces_planar':True})
leafstats=[]
for r in J['added']:
 b=lu[r['id']].Geometry;bb=b.GetBoundingBox(True);assert b.IsValid and b.IsSolid;assert abs(bb.Max.Z-bb.Min.Z-2200)<.01;assert all(ff.IsPlanar(.01)for ff in b.Faces);leafstats.append(r)
assert len(leafstats)==72;groups=collections.Counter((r['floor'],r['group'])for r in leafstats);assert len(groups)==36 and set(groups.values())=={2}
# Door/window void probes on replacement walls only, retaining source geometry and heights.
probes=0
for row in walls:
 b=lu[row['id']].Geometry;z={'3F':8600,'4F':12200,'5F':15800,'6F':19400}[row['floor']]
 for d in P['doors']:
  for seg in d['segments']:
   x=(seg[0][0]+seg[-1][0])/2+P['model_origin'][0];y=(seg[0][1]+seg[-1][1])/2+P['model_origin'][1];assert not b.IsPointInside(G.Point3d(x,y,z+1100),.01,True);probes+=1
 for p in P['windows']:
  ps=p['outer'];x=(min(q[0]for q in ps)+max(q[0]for q in ps))/2+P['model_origin'][0];y=(min(q[1]for q in ps)+max(q[1]for q in ps))/2+P['model_origin'][1]
  for h,inside in [(600,True),(1800,False),(2800,True)]:assert b.IsPointInside(G.Point3d(x,y,z+h),.01,True)==inside;probes+=1
assert protected==274
result={'passed':True,'unchanged_geometry_objects':same,'protected_objects_unchanged':protected,'stair_solids_geometry_unchanged':stairs,'original_layers_unchanged':len(list(base.Layers)),'layer_only_changes':len(changed)-len(wallids),'walls':walls,'door_window_probes':probes,'sliding_groups':len(groups),'sliding_leaves':len(leafstats),'all_new_leaves_height':2200};json.dump(result,open(W+'qa-report.json','w'),ensure_ascii=False,indent=2)
