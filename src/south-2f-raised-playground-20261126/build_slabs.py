import Rhino,System,json,math
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-2f-raised-playground-20261126');F=Rhino.FileIO.File3dm.Read(str(W/'20261125-建模立面（加窗加楼梯）.3dm'));C=Rhino.FileIO.File3dm.Read(str(W/'cad-native.3dm'));J=json.loads((W/'cad-plans.json').read_text());A=json.loads((W/'cad-survey.json').read_text())['leaves'];old=F.Objects.FindId(System.Guid('b5c01b7a-29af-4d1f-8ce1-a499546985ee'));assert old;top=next(f for f in old.Geometry.Faces if abs(f.GetBoundingBox(True).Min.Z-4800)<.001 and abs(f.GetBoundingBox(True).Max.Z-4800)<.001);loops=[l.To3dCurve()for l in top.Loops]
# Multi-anchor floor alignment: common original courtyard corners, not bbox of the new plate.
raw={r['index']:r for r in J[0]['objects']};oldb=[loops[i].GetBoundingBox(True)for i in [1,2,4]];newb=[C.Objects.FindId(System.Guid(A[i]['id'])).Geometry.GetBoundingBox(True)for i in [5,4,2]];ox,oy=J[0]['origin'];deltas=[a.Min.X-(b.Min.X-ox)for a,b in zip(oldb,newb)];dx=sum(deltas)/len(deltas);assert max(deltas)-min(deltas)<.0001;alignment={'dx':dx,'dy':0,'anchor_deltas':deltas,'method':'three unchanged original floor courtyard corners; per blue CAD frame translation'};(W/'alignment.json').write_text(json.dumps(alignment,indent=2))
def source(i,z):
 cv=C.Objects.FindId(System.Guid(A[i]['id'])).Geometry.DuplicateCurve();cv.Transform(G.Transform.Translation(-ox+dx,-oy,z));return cv
# Required command on original top face; no baseline object is altered.
D=__rhino_doc__;D.Objects.UnselectAll();tmp=D.Objects.AddBrep(top.DuplicateFace(False));D.Objects.FindId(tmp).Select(True);before={o.Id for o in D.Objects};assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_DupFaceBorder _Enter',False);created=[o for o in D.Objects if o.Id not in before];assert created
aux=Rhino.FileIO.File3dm()
for o in created:aux.Objects.Add(o.Geometry.Duplicate(),o.Attributes.Duplicate())
assert aux.Write(str(W/'original-2F-DupFaceBorder.3dm'),8)
for o in created:D.Objects.Delete(o.Id,True)
D.Objects.Delete(tmp,True);D.Objects.UnselectAll()
outer=source(8,4800);holes=[source(i,4800)for i in [2,3,4,5]]+[loops[i].DuplicateCurve()for i in [5,6,7]]
# The fifth old inner loop is a courtyard combined with the actual stair opening; preserve the complete opening.
bs=G.Brep.CreatePlanarBreps(outer,.001);assert bs and len(bs)==1;left=bs[0]
for cv in holes:assert left.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[cv])is not None
left.Compact();assert left.IsValid and left.Loops.Count==8
ar=lambda g:G.AreaMassProperties.Compute(g).Area
expected=ar(outer)-sum(ar(h)for h in holes);assert abs(ar(left)-expected)<max(.1,expected*1e-8)
rightcv=source(7,5400);gap=rightcv.PointAtStart.DistanceTo(rightcv.PointAtEnd);assert gap<.1 and gap>0;rightcv=G.PolyCurve();rightcv.Append(source(7,5400));rightcv.Append(G.LineCurve(rightcv.PointAtEnd,rightcv.PointAtStart));assert rightcv.IsClosed
rb=G.Brep.CreatePlanarBreps(rightcv,.001);assert rb and len(rb)==1;right=rb[0];out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;report=[]
for key,face,z,area in [('left4800',left,4800,expected),('playground5400',right,5400,ar(rightcv))]:
 b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,-120)),True);assert b.IsValid and b.IsSolid and not b.DuplicateNakedEdgeCurves(True,True)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 vol=abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume);assert abs(vol-area*120)<max(1,vol*1e-8)
 a=old.Attributes.Duplicate();a.ObjectId=System.Guid.NewGuid();a.Name='2F-'+key+'-120mm楼板';a.SetUserString('AIRun','south-raised-playground-20261126');a.SetUserString('SourceCADMailUID','177');a.SetUserString('FloorBase',str(z));a.SetUserString('Thickness','120');a.SetUserString('PreservedOpenings','all original stair openings, including compound courtyard+stair loop');sid=out.Objects.AddBrep(b,a);report.append({'id':str(sid),'key':key,'top':z,'bottom':z-120,'area':area,'volume':vol,'loops':face.Loops.Count})
assert out.Write(str(W/'2F-new-slabs.3dm'),8);(W/'slab-build-report.json').write_text(json.dumps({'old_id':str(old.Id),'slabs':report,'cad_open_curve_gap_closed_mm':gap,'dupfaceborder_curves':len(created),'alignment':alignment},ensure_ascii=False,indent=2));print({'slabs':report,'gap':gap,'alignment':alignment})
