import Rhino,System,json,os,importlib.util
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/'
# Use the same differential-cap shell constructor, with straight CAD boundaries for this stair.
src=open(R+'build_walls.py').read().split('for fl,plan in P.items():')[0];exec(src);TOL=.000001
J=json.load(open(R+'grand-plan.json'));bs,qa=build({'component':J['component'],'origin':J['origin'],'arcs':[]});assert all(b.IsSolid and b.IsValid for b in bs);basis=J['basis'];xf=G.Transform.Identity;xf.M00=basis['U'][0];xf.M10=basis['U'][1];xf.M01=basis['V'][0];xf.M11=basis['V'][1];xf.M03=basis['O'][0];xf.M13=basis['O'][1]
for b in bs:
 assert b.Transform(xf)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
f=Rhino.FileIO.File3dm();l=Rhino.DocObjects.Layer();l.Name='新大台阶';f.Layers.Add(l);ids=[]
for b in bs:
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.WireDensity=-1;a.ObjectId=System.Guid.NewGuid();a.Name='2F-3F-操场大台阶及舞台'
 for k,v in {'AIRun':'south-update-20261125-mail174','AIRole':'stair_solid','AIFloor':'2F','StairUpperFloor':'3F','StairCore':'grand-playground','StairAssembly':'2F|3F|grand-playground','BuildingZone':'Teaching','RiserCount':25,'RiserHeight':152,'SeatRiserHeight':456,'StageElevation':5712,'LowerElevation':4800,'UpperElevation':8600,'WallMethod':'planar differential caps; merged closed solid','SourceCADMailUID':174}.items():a.SetUserString(k,str(v))
 f.Objects.AddBrep(b,a);ids.append(str(a.ObjectId))
assert f.Write(R+'grand-stair-parts.3dm',8);json.dump({'ids':ids,'qa':qa,'stage_z':5712,'riser':152,'big_riser':456,'top':8600,'bottom':4800},open(R+'grand-build-report.json','w'),ensure_ascii=False,indent=2);result={'parts':len(bs),'stage_z':5712,'qa':qa}
