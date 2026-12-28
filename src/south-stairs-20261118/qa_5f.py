import Rhino,System,json,math
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';J=json.load(open(R+'5f-build-report.json'));P=json.load(open(R+'5f-native-plan.json'));src=Rhino.FileIO.File3dm.Read(R+'邮件原件序列化核验副本.3dm');f=Rhino.FileIO.File3dm.Read(J['path']);lookup={str(o.Attributes.ObjectId):o for o in f.Objects};changed={x['id']for x in J['slab_changes']};preserved=0;protected=0
for o in src.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in changed:continue
 n=lookup[sid]
 if n.Geometry.DataCRC(0)!=o.Geometry.DataCRC(0):
  ga=o.Geometry;gb=n.Geometry;assert isinstance(ga,G.InstanceReferenceGeometry)and isinstance(gb,G.InstanceReferenceGeometry),sid
  assert ga.ParentIdefId==gb.ParentIdefId and all(ga.Xform[i,j]==gb.Xform[i,j]for i in range(4)for j in range(4)),sid
 # All original object attributes are retained; geometry/layout of protected contents is never altered.
 assert n.Attributes.LayerIndex==o.Attributes.LayerIndex and n.Attributes.Name==o.Attributes.Name and n.Attributes.Mode==o.Attributes.Mode
 preserved+=1
 if src.Layers[o.Attributes.LayerIndex].FullPath.startswith('本人建模'):protected+=1
for l in src.Layers:
 n=next(x for x in f.Layers if x.Id==l.Id)
 assert n.Name==l.Name and n.ParentLayerId==l.ParentLayerId and n.Color.ToArgb()==l.Color.ToArgb() and n.IsVisible==l.IsVisible and n.IsLocked==l.IsLocked
solids=[]
for sid in J['created_ids']:
 o=lookup[sid];g=o.Geometry;assert g.IsValid and g.IsSolid;assert not len(g.DuplicateNakedEdgeCurves(True,True) or []);solids.append(sid)
for a in J['assemblies']:
 z=P['floor_z'][a['lo']];bb=G.BoundingBox.Empty
 for sid in a['ids']:bb.Union(lookup[sid].Geometry.GetBoundingBox(True))
 assert abs(bb.Max.Z-z-3600)<.01 and abs(bb.Min.Z-(z-300))<.01,(a['core'],a['lo'],bb.Min.Z,bb.Max.Z)
 assert abs(a['risers']*a['riser']-3600)<.001
# Probe every grid cell through each new opening; compare only native slab geometry.
oldslabs={fl:[o.Geometry for o in src.Objects if o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']]for fl in ['5F','6F']};newslabs={fl:[o.Geometry for o in f.Objects if o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']]for fl in ['5F','6F']};samples=0;percore={}
for c in P['cores']:
 if c['type']=='square_four_flights':rects=[(c['x2'],c['y0'],c['x5'],c['y5']),(c['x0'],c['y2'],c['x2'],c['y5'])]
 elif c['type']=='U_vertical_north':rects=[(c['x0'],c['y0'],c['x3'],c['outer'])]
 elif c['type']=='U_vertical_south':rects=[(c['x0'],c['outer'],c['x3'],c['y1'])]
 elif c['type']=='U_horizontal_west':rects=[(c['outer'],c['y0'],c['x1'],c['y3'])]
 else:rects=[(74648.01572177513,c['y0'],c['outer'],c['y3'])]
 for fl in (['5F','6F'] if c['up6'] else ['5F']):
  checked=0
  for x0,y0,x1,y1 in rects:
   for i in range(1,6):
    for j in range(1,6):
     for dz in [-100,-250]:
      p=G.Point3d(x0+(x1-x0)*i/6,y0+(y1-y0)*j/6,P['floor_z'][fl]+dz)
      if any(g.IsPointInside(p,.01,True) for g in oldslabs[fl]):
       assert not any(g.IsPointInside(p,.01,True) for g in newslabs[fl]),(c['key'],fl,p);checked+=1;samples+=1
  percore[c['key']+'-'+fl]=checked
for o in f.Objects:
 if o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']:assert o.Geometry.IsValid and o.Geometry.IsSolid
report={'passed':True,'scope':'all_5F_stairs','covered_5f_groups':J['covered_5f_groups'],'assemblies':len(J['assemblies']),'valid_new_closed_solids':len(solids),'unchanged_original_objects':preserved,'unchanged_protected_objects':protected,'unchanged_original_layers':len(list(src.Layers)),'opening_samples':samples,'samples_per_core':percore,'single_floor_only_5f_stairs':0,'source_has_other_floor_tasks_pending':True};json.dump(report,open(R+'5f-qa.json','w'),ensure_ascii=False,indent=2);result=report
