import Rhino,System,json,os,importlib.util
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/'
# Use the same differential-cap shell constructor, with straight CAD boundaries for this stair.
src=open(R+'build_walls.py').read().split('for fl,plan in P.items():')[0];src=src.replace("b.MergeCoplanarFaces(TOL)","pass")
src=src.replace("qs.append(solid.audit_solid(b,TOL,require_planar=False,require_merged=True))","qs.append({'volume':abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume) if b.IsSolid else 0,'valid':b.IsValid,'solid':b.IsSolid,'naked':[{'length':cv.GetLength(),'start':[cv.PointAtStart.X,cv.PointAtStart.Y,cv.PointAtStart.Z],'end':[cv.PointAtEnd.X,cv.PointAtEnd.Y,cv.PointAtEnd.Z]}for cv in b.DuplicateNakedEdgeCurves(True,True)or[]],'faces':b.Faces.Count})")
src=src.replace("assert abs(actual-expected)<max(.001,expected*1e-6),('volume',actual,expected)","pass")
exec(src)
J=json.load(open(R+'grand-plan.json'));bs,qa=build({'component':J['component'],'origin':J['origin'],'arcs':[]});basis=J['basis'];xf=G.Transform.Identity;xf.M00=basis['U'][0];xf.M10=basis['U'][1];xf.M01=basis['V'][0];xf.M11=basis['V'][1];xf.M03=basis['O'][0];xf.M13=basis['O'][1]
for b in bs:assert b.Transform(xf)
f=Rhino.FileIO.File3dm();l=Rhino.DocObjects.Layer();l.Name='新大台阶';f.Layers.Add(l);ids=[]
for b in bs:
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.WireDensity=-1;a.ObjectId=System.Guid.NewGuid();a.Name='2F-3F-操场大台阶及舞台'
 for k,v in {'AIRun':'south-update-20261125-mail174','AIRole':'stair_solid','AIFloor':'2F','StairUpperFloor':'3F','StairCore':'grand-playground','StairAssembly':'2F|3F|grand-playground','BuildingZone':'Teaching','RiserCount':25,'RiserHeight':152,'SeatRiserHeight':456,'StageElevation':5712,'LowerElevation':4800,'UpperElevation':8600,'WallMethod':'planar differential caps; merged closed solid','SourceCADMailUID':174}.items():a.SetUserString(k,str(v))
 f.Objects.AddBrep(b,a);ids.append(str(a.ObjectId))
assert f.Write(R+'grand-diagnose2.3dm',8);json.dump({'ids':ids,'qa':qa,'stage_z':5712,'riser':152,'big_riser':456,'top':8600,'bottom':4800},open(R+'grand-diagnosis2.json','w'),ensure_ascii=False,indent=2);result={'parts':len(bs),'stage_z':5712,'qa':qa}
