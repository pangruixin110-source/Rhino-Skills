import Rhino,System,json,collections
G=Rhino.Geometry;W='.//artifacts/south-windows-20261125/';J=json.load(open(W+'build-report.json'));P=json.load(open(W+'plan.json'));Q=json.load(open(W+'qa-plan.json'));source=Rhino.FileIO.File3dm.Read(W+'base.3dm');f=Rhino.FileIO.File3dm.Read(J['full']);old={str(o.Attributes.ObjectId):o for o in source.Objects};new={str(o.Attributes.ObjectId):o for o in f.Objects};removed=set(J['removed_wall_ids']);updated=set(J['changed_ids']);wallIDs={sid for r in J['walls']for sid in r['ids']};windowIDs={r['id']for r in J['windows']};unchanged=0;protected=0;dorm=0;stair=0
props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity']
def attrs(a):
 u=a.GetUserStrings();return {'props':[str(getattr(a,k))for k in props],'users':{k:u[k]for k in u.AllKeys},'color':a.ObjectColor.ToArgb(),'groups':list(a.GetGroupList()or[])}
for sid,o in old.items():
 if sid in removed or sid in windowIDs:continue
 n=new[sid];a=o.Geometry;b=n.Geometry
 if a.DataCRC(0)!=b.DataCRC(0):assert isinstance(a,G.InstanceReferenceGeometry)and isinstance(b,G.InstanceReferenceGeometry)and a.ParentIdefId==b.ParentIdefId and all(a.Xform[i,k]==b.Xform[i,k]for i in range(4)for k in range(4)),(sid,'unrelated geometry')
 assert attrs(o.Attributes)==attrs(n.Attributes),(sid,'unrelated attributes');unchanged+=1;layer=source.Layers[o.Attributes.LayerIndex].FullPath;protected+=layer.startswith('本人建模');dorm+=layer.startswith('AI建模::宿舍');stair+=o.Attributes.GetUserString('AIRole')=='stair_solid'
assert set(new)==(set(old)-removed)|wallIDs
for l in source.Layers:
 n=next(ll for ll in f.Layers if ll.Id==l.Id)
 for k in ['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight']:assert getattr(l,k)==getattr(n,k)
 assert l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb()
assert protected==274 and stair==172
# Solid reports computed on save-read geometry, with no high-order moments.
for r in J['walls']:
 for sid in r['ids']:
  b=new[sid].Geometry;assert b.IsValid and b.IsSolid and all(ff.IsPlanar(.01)for ff in b.Faces);assert not len(b.DuplicateNakedEdgeCurves(True,True)or[])
 volume=sum(G.VolumeMassProperties.Compute(new[s].Geometry,True,False,False,False).Volume for s in r['ids']);expected=next(p['component']['expected_volume']for p in P['components']if p['floor']==r['floor']and p['index']==r['index']);assert abs(volume-expected)<max(1,expected*1e-6)
# Resolve true instance bounds without modifying shared definitions.
defs={d.Id:d for d in f.AllInstanceDefinitions};byguid={o.Attributes.ObjectId:o for o in f.Objects}
def bounds(g,x=G.Transform.Identity):
 if isinstance(g,G.InstanceReferenceGeometry):
  bb=G.BoundingBox.Empty
  for oid in defs[g.ParentIdefId].GetObjectIds():bb.Union(bounds(byguid[oid].Geometry,x*g.Xform))
  return bb
 d=g.Duplicate();d.Transform(x);return d.GetBoundingBox(True)
for r in J['windows']:
 b=bounds(new[r['id']].Geometry);assert abs(b.Min.Z-r['bottom'])<.01 and abs(b.Max.Z-r['top'])<.01
 # Shared definitions and all XY coordinates stay in place.
 a=old[r['id']].Geometry;c=new[r['id']].Geometry;assert isinstance(a,G.InstanceReferenceGeometry)and a.ParentIdefId==c.ParentIdefId;assert all(a.Xform[i,k]==c.Xform[i,k]for i in [0,1]for k in range(4))
# Independent material probes against BOTH old and new shells, including the120mm change band.
wallmap={(r['floor'],r['index']):r for r in J['walls']};fail=[];checked=0
for row in Q['component_probes']:
 r=wallmap[(row['floor'],row['component'])];p=G.Point3d(*row['point']);oldactual=any(old[s].Geometry.IsPointInside(p,.01,True)for s in r['old_ids']);actual=any(new[s].Geometry.IsPointInside(p,.01,True)for s in r['ids']);checked+=1
 if oldactual!=row['expected_old']or actual!=row['expected_new']:fail.append({'probe':row,'old_actual':oldactual,'new_actual':actual})
 if checked%500==0:json.dump({'material_probes_done':checked,'total':len(Q['component_probes']),'failures':len(fail)},open(W+'qa-progress.json','w'))
# Window sill/head boundary checks, scoped spatially to actual teaching wall bodies.
wallbyfloor=collections.defaultdict(list)
for o in f.Objects:
 a=o.Attributes
 if a.GetUserString('AIRole')=='wall_solid'and a.GetUserString('BuildingZone')=='Teaching':wallbyfloor[a.GetUserString('AIFloor')].append((o.Geometry,o.Geometry.GetBoundingBox(True)))
for row in Q['window_probes']:
 p=G.Point3d(*row['point']);actual=any(b.IsPointInside(p,.01,True)for b,bb in wallbyfloor[row['floor']]if bb.Min.X-.01<=p.X<=bb.Max.X+.01 and bb.Min.Y-.01<=p.Y<=bb.Max.Y+.01 and bb.Min.Z-.01<=p.Z<=bb.Max.Z+.01)
 if actual!=row['expected']:fail.append({'window_probe':row,'actual':actual})
result={'passed':not fail,'unrelated_objects_geometry_and_attributes_unchanged':unchanged,'protected_unchanged':protected,'dorm_unchanged':dorm,'stair_solids_unchanged':stair,'windows_updated':len(windowIDs),'new_wall_solids':len(wallIDs),'removed_wall_pieces':len(removed),'material_probes':checked,'window_sill_head_probes':len(Q['window_probes']),'floor_window_heads':P['teaching_window_heads'],'exceptions':P['exceptions'],'failures':fail};json.dump(result,open(W+'qa-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in result.items()if k!='failures'}
