import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';p=json.load(open(r+'update-plan.json'))['floors'];fix=json.load(open(r+'correction-plan.json'));src=Rhino.FileIO.File3dm.Read(r+'verified-parts.3dm');m=json.load(open(r+'merge-report.json'));report=[];removed=[];added=[]
exec(open(r+'scripts/correct_geometry.py').read().split("for f,rows in fix['lintels'].items():")[0].split("m=json.load")[0] if False else 'pass')
def ext(poly,z,h):
 cv=lambda ps:G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps]);out=[]
 for face in G.Brep.CreatePlanarBreps([cv(poly['outer'])],.01):
  b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,h)),True)
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
  out.append(b)
 return out
s=Rhino.DocObjects.ObjectEnumeratorSettings();s.HiddenObjects=True;s.NormalObjects=True;s.LockedObjects=True
for f,rows in fix['lintels'].items():
 items=[x for x in src.Objects if x.Attributes.GetUserString('AIRole')=='wall_solid' and x.Attributes.GetUserString('AIFloor')==f];old=[o for o in doc.Objects.GetObjectList(s) if o.Attributes.GetUserString('AIRole')=='wall_solid' and o.Attributes.GetUserString('AIFloor')==f and o.Attributes.GetUserString('BuildingZone')=='Dormitory'];wallgeo=[x.Geometry.DuplicateBrep() for x in items]
 for b in wallgeo:
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 beams=[b for row in rows for b in ext(row['poly'],p[f]['z']+2200,1100)];total=wallgeo+beams;v0=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in wallgeo);expected=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in total);bs=G.Brep.CreateBooleanUnion(total,.01)
 actual=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in bs or [])
 good=bool(bs) and all(b.IsValid and b.IsSolid for b in bs) and v0<=actual<=expected+1 and abs(expected-actual)<expected*.001
 if not good:
  bs=total;actual=expected
  # Remove tiny jamb overlaps from each beam before keeping separate solids.
  clipped=[]
  for b in beams:
   q=G.Brep.CreateBooleanDifference([b],wallgeo,.01)
   if q and all(v.IsValid and v.IsSolid for v in q):clipped.extend(q)
   else:raise Exception('Beam clipping failed')
  bs=wallgeo+clipped;actual=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in bs)
 if actual<v0:raise Exception('Lost dorm wall volume')
 a=old[0].Attributes.Duplicate();a.ObjectId=System.Guid.Empty
 for b in bs:
  oid=doc.Objects.AddBrep(b,a);assert oid!=System.Guid.Empty;added.append(str(oid))
 for o in old:removed.append(str(o.Id));doc.Objects.Show(o.Id,True);assert doc.Objects.Delete(o.Id,True)
 report.append({'floor':f,'walls_before_m3':v0/1e9,'expected_max_m3':expected/1e9,'walls_after_m3':actual/1e9,'closed_bodies':len(bs),'union_used':good,'orientations':[str(x.Geometry.SolidOrientation) for x in items]})
m['created_ids']=[x for x in m['created_ids'] if x not in removed]+added;m['restored_wall_ids']=added;json.dump(m,open(r+'merge-report.json','w'));json.dump(report,open(r+'wall-volume-qa.json','w'));result=report
