tol=.01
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
