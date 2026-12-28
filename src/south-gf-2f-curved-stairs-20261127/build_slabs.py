import Rhino,System,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');B=json.loads((W/'baseline.json').read_text());F=Rhino.FileIO.File3dm.Read(B['path']);C=Rhino.FileIO.File3dm.Read(str(W/'cad-native.3dm'));J=json.loads((W/'cad-plans.json').read_text());A=json.loads((W/'cad-survey.json').read_text())['leaves'];out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;tol=.001;reports=[];plans=[];dx2=.04299509665
ids={'GF':'007e99af-9be6-4213-9252-d74d8e1c0908','1F':'9e230609-c803-46a1-8cf6-1319fd4320e8','2F':'58602a84-c2b3-44e7-88d9-4e513551cfd5','2Ffield':'579d4ca5-3fc3-4e9d-a2ff-1bab9753bd25'}
def cv(i,fi,z):
 c=C.Objects.FindId(System.Guid(A[i]['id'])).Geometry.DuplicateCurve();xf=G.Transform.Identity
 for iid in A[i]['path']:xf=xf*C.Objects.FindId(System.Guid(iid)).Geometry.Xform
 c.Transform(xf);ox,oy=J[fi]['origin'];c.Transform(G.Transform.Translation(-ox+(dx2 if fi==1 else 0),-oy,z));return c
def oldholes(sid,z,indices):
 o=F.Objects.FindId(System.Guid(sid));zz=o.Geometry.GetBoundingBox(True).Max.Z;top=next(f for f in o.Geometry.Faces if abs(f.GetBoundingBox(True).Min.Z-zz)<.001 and abs(f.GetBoundingBox(True).Max.Z-zz)<.001);ans=[]
 for i in indices:
  c=top.Loops[i].To3dCurve();c=G.Curve.ProjectToPlane(c,G.Plane.WorldXY);c.Transform(G.Transform.Translation(0,0,z));ans.append(c)
 return ans
ar=lambda x:G.AreaMassProperties.Compute(x).Area
for key,fi,idx,z,oldkey,holes in [('GF-low',0,278,-4500,'GF',oldholes(ids['GF'],-4500,range(1,6))),('GF-raised',0,279,-3100,'GF',[]),('1F',2,294,0,'1F',[cv(292,2,0)]+oldholes(ids['1F'],0,range(2,13))),('2F-low',1,287,4800,'2F',[cv(i,1,4800)for i in [282,283,284,285,290]]+oldholes(ids['2F'],4800,[5,6,7])),('2F-field',1,286,5400,'2Ffield',[])]:
 outer=cv(idx,fi,z);gap=outer.PointAtStart.DistanceTo(outer.PointAtEnd)
 if not outer.IsClosed:
  assert gap<.1;pc=G.PolyCurve();pc.Append(outer);pc.Append(G.LineCurve(pc.PointAtEnd,pc.PointAtStart));outer=pc
 curves=G.Curve.CreateBooleanDifference.Overloads[G.Curve,System.Collections.Generic.IEnumerable[G.Curve],System.Double](outer,System.Array[G.Curve](holes),tol)if holes else[outer];assert curves,(key,'boolean');faces=G.Brep.CreatePlanarBreps(curves,tol);assert faces,(key,'planar');area=0;parts=[]
 for n,f in enumerate(faces):
  assert f.IsValid and f.Faces.Count==1,(key,'valid');face=f.Faces[0];a=ar(f)
  assert a>1,(key,'small piece',a)
  brep=face.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,-120)),True);assert brep.IsValid and brep.IsSolid and not brep.DuplicateNakedEdgeCurves(True,True)
  if brep.SolidOrientation==G.BrepSolidOrientation.Inward:brep.Flip()
  v=abs(G.VolumeMassProperties.Compute(brep,True,False,False,False).Volume);assert abs(v-a*120)<max(1,v*1e-8)
  old=F.Objects.FindId(System.Guid(ids[oldkey]));attr=old.Attributes.Duplicate();attr.ObjectId=System.Guid.NewGuid();attr.RemoveFromAllGroups();attr.Name=key+'-120mm楼板-'+str(n)
  for k,x in {'AIRun':'south-gf-2f-curved-20261127','AIRole':'slab_solid_120','AIFloor':key.split('-')[0],'FloorBase':str(z),'Thickness':'120','SourceCADMailUID':'180','SourceCADSHA256':'90a1cb82fd894a139894750a078db22084b0aa0473042336d48d37876dc314bb','ReplacedSlab':ids[oldkey],'SourceCurveIndex':str(idx),'PreservedOpenings':'original stair and local-drop voids; updated CAD courtyard boundaries; original compound opening clipped by new slab domain'}.items():attr.SetUserString(k,x)
  sid=out.Objects.AddBrep(brep,attr);area+=a;parts.append({'id':str(sid),'area':a,'volume':v,'loops':face.Loops.Count})
 reports.append({'key':key,'top':z,'bottom':z-120,'source_index':idx,'outer_area':ar(outer),'area':area,'parts':parts,'source_gap_closed':gap if gap>0 else 0,'old_id':ids[oldkey]});print(key,len(parts),'area',area,'holes',sum(x['loops']-1 for x in parts))
assert out.Write(str(W/'new-slabs.3dm'),8);(W/'slab-build-report.json').write_text(json.dumps({'slabs':reports,'remove_ids':list(ids.values()),'alignment':{'GF':[0,0],'1F':[0,0],'2F':[dx2,0]},'preserved_local_drop_slab_ids':'All existing dropped1F slab pieces retained unchanged'},ensure_ascii=False,indent=2))
