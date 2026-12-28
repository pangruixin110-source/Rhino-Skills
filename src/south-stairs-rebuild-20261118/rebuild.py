import Rhino,System,json,os,math
G=Rhino.Geometry;R='.//artifacts/south-stairs-rebuild-20261118/';O=R.replace('stairs-rebuild','stairs-all');source=json.load(open(O+'package.json'))['model'];f=Rhino.FileIO.File3dm.Read(source);J=json.load(open(O+'build-report.json'));target=set(J['new_stair_ids']+J['retained_5f_stairs']);tol=.01;rows=[];built=[]
def loops_of(face):return [l.To3dCurve()for l in face.Loops]
def reconstruct(g):
 vol=abs(G.VolumeMassProperties.Compute(g).Volume);fs=[]
 for face in g.Faces:
  ok,pl=face.TryGetPlane(tol)
  if ok:
   am=G.AreaMassProperties.Compute(face);loops=loops_of(face);segs=sum(len(c.DuplicateSegments()or[c])for c in loops);fs.append((face,pl,am.Area,am.Centroid,loops,segs))
 candidates=[]
 for a in fs:
  for b in fs:
   if a[0].FaceIndex>=b[0].FaceIndex:continue
   if abs(a[2]-b[2])>max(.1,a[2]*1e-7):continue
   v=b[3]-a[3];dist=v.Length
   if dist<tol:continue
   if G.Vector3d.CrossProduct(v,a[1].Normal).Length>.01:continue
   if abs(abs(G.Vector3d.Multiply(a[1].Normal,b[1].Normal))-1)>1e-7:continue
   if abs(a[2]*dist-vol)>max(10,vol*1e-5):continue
   candidates.append((a[5],a[2],a,b,v))
 assert candidates,'No valid extrusion profile'
 _,_,a,b,v=max(candidates,key=lambda x:(x[0],x[1]));parts=[]
 # Extrude each straight segment of the single closed side profile, cap both ends.
 # This yields explicit planar faces rather than one kinked spline surface.
 for c in a[4]:
  for seg in c.DuplicateSegments()or[c]:
   assert seg.IsLinear(tol)
   s=G.Surface.CreateExtrusion(seg,v);assert s
   parts.append(s.ToBrep())
 caps=G.Brep.CreatePlanarBreps(a[4],tol);assert caps and len(caps)==1
 parts.append(caps[0]);end=caps[0].DuplicateBrep();end.Transform(G.Transform.Translation(v));parts.append(end)
 joined=G.Brep.JoinBreps(parts,tol);assert joined and len(joined)==1
 ng=joined[0];ng.MergeCoplanarFaces(tol);ng.Compact()
 if ng.SolidOrientation==G.BrepSolidOrientation.Inward:ng.Flip()
 assert ng.IsValid and ng.IsSolid and not len(ng.DuplicateNakedEdgeCurves(True,True)or[])
 assert all(face.IsPlanar(tol)for face in ng.Faces)
 nv=abs(G.VolumeMassProperties.Compute(ng).Volume);assert abs(vol-nv)<max(10,vol*1e-5),(vol,nv)
 bb=g.GetBoundingBox(True);nb=ng.GetBoundingBox(True);assert bb.Min.DistanceTo(nb.Min)<tol and bb.Max.DistanceTo(nb.Max)<tol
 return ng,{'profile_edges':a[5],'extrusion_vector':[v.X,v.Y,v.Z],'old_faces':g.Faces.Count,'new_faces':ng.Faces.Count,'old_volume':vol,'new_volume':nv}
# Build and validate all replacements in memory before deleting any old stair.
for o in list(f.Objects):
 if str(o.Attributes.ObjectId)not in target:continue
 
 try:ng,row=reconstruct(o.Geometry)
 except Exception as e:raise Exception(o.Attributes.Name+': '+str(e))
 json.dump({'processed':len(built)+1,'of':len(target),'current':o.Attributes.Name},open(R+'build-progress.json','w'),ensure_ascii=False)
 at=o.Attributes.Duplicate();oldid=str(at.ObjectId);at.ObjectId=System.Guid.NewGuid();at.WireDensity=-1;at.SetUserString('PreviousStairId',oldid);at.SetUserString('RebuildMethod','closed-planar-profile / linear-extrude / planar-caps / merge-coplanar');at.SetUserString('RebuildRun','south-stairs-profile-20261118');built.append((oldid,ng,at));row.update(old_id=oldid,new_id=str(at.ObjectId),name=at.Name,core=at.GetUserString('StairCore'));rows.append(row)
assert len(built)==len(target)==194
for oldid,g,at in built:
 assert f.Objects.Delete(System.Guid(oldid));f.Objects.Add(g,at)
# No object outside the explicitly listed previous stair IDs is removed or modified.
out=R+'20261118-全楼楼梯剖面拉伸重建-第1次修改.3dm';assert not os.path.exists(out);assert f.Write(out,8)
report={'source':source,'path':out,'old_ids':sorted(target),'new_ids':[str(a.ObjectId)for _,_,a in built],'solids':len(built),'rows':rows,'scope':'stair solids only; slabs and other objects preserved','isocurves_hidden':True,'all_faces_planar':True}
json.dump(report,open(R+'rebuild-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in report.items()if k not in ['rows','old_ids','new_ids']}
