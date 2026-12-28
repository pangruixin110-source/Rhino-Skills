import Rhino,System,json,os,collections,math
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/';F=json.load(open(R+'frame-plan.json'));J=json.load(open(R+'inspection.json'));base=Rhino.FileIO.File3dm.Read(R+'base.3dm');cur=Rhino.FileIO.File3dm.Read(R+'boundary-curves.3dm');void=Rhino.FileIO.File3dm.Read(R+'preserved-voids.3dm');lookup={str(o.Attributes.ObjectId):o for o in cur.Objects};rr=json.load(open(R+'boundary-records.json'));out=Rhino.FileIO.File3dm.Read(R+'base.3dm');added=[];removed=[];floors=[];fixes=[];maskrows=json.load(open(R+'preserved-voids.json'));skiproof=set()
# Roof void positions are explicitly preserved, including a slightly redrawn CAD well.
for r in rr:
 if not r['kind'].startswith('cad')or r.get('floor')!='RF':continue
 frame=next(f for f in F if f['floor']=='RF');c=lookup[r['id']].Geometry.DuplicateCurve();c.Transform(G.Transform.Translation(*frame['offset'],0));bb=c.GetBoundingBox(True)
 if r.get('area',1e20)and r['area']<40000000:
  for mr in maskrows:
   if mr['floor']!='RF':continue
   oc=lookup[mr['boundary_id']].Geometry;ob=oc.GetBoundingBox(True)
   if bb.Min.X<ob.Max.X and bb.Max.X>ob.Min.X and bb.Min.Y<ob.Max.Y and bb.Max.Y>ob.Min.Y:skiproof.add(r['id'])
assert len(skiproof)==2

def solid(face,z0,z1):
 q=face.DuplicateFace(False);q.Transform(G.Transform.Translation(0,0,z0-q.GetBoundingBox(True).Center.Z));b=q.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,z1-z0)),True);assert b and b.IsValid and b.IsSolid
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 return b
for frame in F:
 fl=frame['floor'];cs=[]
 for sid in frame['curves']:
  if sid in skiproof:continue
  c=lookup[sid].Geometry.DuplicateCurve();c.Transform(G.Transform.Translation(*frame['offset'],0))
  if not c.IsClosed:
   gap=c.PointAtStart.DistanceTo(c.PointAtEnd);assert gap<.1,(fl,gap);ok,pl=c.TryGetPolyline();assert ok
   ps=list(pl);ps[-1]=ps[0];c=G.PolylineCurve(ps);fixes.append({'floor':fl,'boundary':sid,'closed_gap_mm':gap})
  assert c.IsClosed and c.IsValid;cs.append(c)
 faces=G.Brep.CreatePlanarBreps(cs,.01);assert faces and all(b.IsValid for b in faces),(fl,'new CAD planar faces')
 bodies=[solid(face,-500,500)for b in faces for face in b.Faces];inputarea=sum(abs(G.VolumeMassProperties.Compute(b).Volume)/1000 for b in bodies);un=G.Brep.CreateBooleanUnion(bodies,.01)
 unionfallback=False
 if un is not None and all(b.IsValid and b.IsSolid for b in un) and abs(sum(abs(G.VolumeMassProperties.Compute(b).Volume)/1000 for b in un)-inputarea)<1000:bodies=list(un)
 else:unionfallback=True
 assert fl!='3F'or len(bodies)==1,'3F must remain continuous'
 masks=[o.Geometry for o in void.Objects if o.Attributes.GetUserString('AIFloor')==fl]
 area0=sum(abs(G.VolumeMassProperties.Compute(b).Volume)/1000 for b in bodies)
 if masks:
  cutbodies=[]
  for body in bodies:
   bb=body.GetBoundingBox(True);active=[m for m in masks if bb.Min.X<m.GetBoundingBox(True).Max.X and bb.Max.X>m.GetBoundingBox(True).Min.X and bb.Min.Y<m.GetBoundingBox(True).Max.Y and bb.Max.Y>m.GetBoundingBox(True).Min.Y]
   if not active:cutbodies.append(body);continue
   difference=G.Brep.CreateBooleanDifference([body],active,.01);assert difference is not None,(fl,'preserved void cut');cutbodies.extend(difference)
  bodies=cutbodies
 assert all(b.IsValid and b.IsSolid for b in bodies),(fl,'cut validity')
 net=sum(abs(G.VolumeMassProperties.Compute(b).Volume)/1000 for b in bodies);orig=[o for o in base.Objects if o.Attributes.GetUserString('AIFloor')==fl and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100']and not o.Attributes.GetUserString('LocalDrop')];assert orig
 row={'floor':fl,'raw_area_m2':area0/1e6,'final_area_m2':net/1e6,'preserved_void_intersection_m2':(area0-net)/1e6,'union_preserved_separate_regions':unionfallback,'raw_regions':len(faces),'final_regions':len(bodies),'old_ids':[str(o.Attributes.ObjectId)for o in orig],'new_ids':[],'z_by_role':{}}
 # Skip genuinely unchanged B1, GF and 1F after applying original openings/drops.
 oldarea=sum(abs(G.VolumeMassProperties.Compute(o.Geometry).Volume)/200 for o in orig if o.Attributes.GetUserString('AIRole')=='slab_finish_200')
 if fl in ['B1','GF','1F'] and abs(net-oldarea)<10000:
  row['unchanged']=True;floors.append(row);continue
 for o in orig:assert out.Objects.Delete(o.Attributes.ObjectId);removed.append(str(o.Attributes.ObjectId))
 for role in ['slab_finish_200','slab_structure_100']:
  templates=[o for o in orig if o.Attributes.GetUserString('AIRole')==role];zs={(round(o.Geometry.GetBoundingBox(True).Min.Z,4),round(o.Geometry.GetBoundingBox(True).Max.Z,4))for o in templates};assert len(zs)==1,(fl,role,zs);z0,z1=next(iter(zs));row['z_by_role'][role]=[z0,z1]
  for k,b in enumerate(bodies):
   g=b.DuplicateBrep();xf=G.Transform.Identity;xf.M22=(z1-z0)/1000;xf.M23=z0+500*xf.M22;assert g.Transform(xf);assert g.IsValid and g.IsSolid;area=abs(G.VolumeMassProperties.Compute(b).Volume)/1000;v=abs(G.VolumeMassProperties.Compute(g).Volume);assert abs(v-area*(z1-z0))<max(1,v*1e-7)
   center=g.GetBoundingBox(True).Center;template=min(templates,key=lambda o:o.Geometry.GetBoundingBox(True).Center.DistanceTo(center));a=template.Attributes.Duplicate();a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+role+'-UID172-'+str(k+1);a.WireDensity=-1
   for key,value in {'AIRun':'south-slabs-20261120','AIRole':role,'AIFloor':fl,'SourceCADMailUID':'172','SourceCADSHA256':'4bc2f1f734cbfd2954b4999c61af0ba1195522b467dbea8f8ea6c1316938a20e','SourceFrame':frame['source_frame'],'FrameTranslation':json.dumps(frame['offset']),'PreservedOpenings':'original actual voids and drops','ReplacedSlabIDs':json.dumps(row['old_ids']),'ContourBasis':'UID172 exact Rhino curves; original horizontal-face DupFaceBorder; original void difference','BuildingZone':'CAD-continuous-region'}.items():a.SetUserString(key,str(value))
   out.Objects.AddBrep(g,a);sid=str(a.ObjectId);row['new_ids'].append(sid);added.append({'id':sid,'floor':fl,'role':role,'area_m2':area/1e6,'z':[z0,z1],'volume':v})
 floors.append(row);json.dump(floors,open(R+'build-progress.json','w'),ensure_ascii=False,indent=2)
path=R+'20261120-楼板线更新保留楼梯洞口-第4次修改.3dm';assert not os.path.exists(path);assert out.Write(path,8);report={'source':R+'base.3dm','path':path,'added':added,'removed':removed,'floors':floors,'microgap_repairs':fixes,'roof_cad_wells_replaced_with_original':list(skiproof),'local_drop_ids_retained':[r['id']for r in J['slabs']if r['users'].get('LocalDrop')]};json.dump(report,open(R+'build-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'new_slabs':len(added),'removed_slabs':len(removed),'retained_local_drop_parts':len(report['local_drop_ids_retained']),'floors':[{'floor':r['floor'],'area_m2':r['final_area_m2'],'unchanged':r.get('unchanged',False)}for r in floors]}
