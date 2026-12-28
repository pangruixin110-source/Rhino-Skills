import Rhino,System,json,os,collections
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/';old=Rhino.FileIO.File3dm.Read(R+'prestairs-faces.3dm');base=Rhino.FileIO.File3dm.Read(R+'base.3dm');out=Rhino.FileIO.File3dm();l=Rhino.DocObjects.Layer();l.Name='preserved-voids';out.Layers.Add(l);out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;parts=collections.defaultdict(list);records=[]
def extrusion(face):
 f=face.DuplicateFace(False);f.Transform(G.Transform.Translation(0,0,-1000-f.GetBoundingBox(True).Center.Z));b=f.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,2000)),True);assert b.IsValid and b.IsSolid
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 return b
for o in base.Objects:
 a=o.Attributes
 if a.GetUserString('AIRole')!='slab_finish_200'or a.GetUserString('LocalDrop'):continue
 g=o.Geometry;b=g.ToBrep()if isinstance(g,G.Extrusion)else g;face=max((f for f in b.Faces if f.IsPlanar(.01)and abs(f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid).Z)>.999),key=lambda f:f.GetBoundingBox(True).Center.Z);parts[a.GetUserString('AIFloor')].append(extrusion(face))
for fl,bl in parts.items():
 if fl in ['B1','RF']:continue
 pre=[extrusion(o.Geometry.Faces[0])for o in old.Objects if o.Attributes.GetUserString('AIFloor')==fl];res=G.Brep.CreateBooleanDifference(pre,bl,.01);assert res is not None,fl
 for g in res:
  assert g.IsValid and g.IsSolid;v=abs(G.VolumeMassProperties.Compute(g).Volume)
  if v<2:continue
  aa=Rhino.DocObjects.ObjectAttributes();aa.LayerIndex=0;aa.SetUserString('AIFloor',fl);aa.SetUserString('Kind','old actual stair holes and local drops');out.Objects.AddBrep(g,aa);records.append({'floor':fl,'area_m2':v/2000/1e6,'bbox':[list(g.GetBoundingBox(True).Min),list(g.GetBoundingBox(True).Max)]})
# Roof has two pre-existing service/stairwell voids, predating the newly built flights.
curves=Rhino.FileIO.File3dm.Read(R+'boundary-curves.3dm');rr=json.load(open(R+'boundary-records.json'));srcids={str(o.Attributes.ObjectId):o for o in curves.Objects}
for o in base.Objects:
 a=o.Attributes
 if a.GetUserString('AIFloor')!='RF'or a.GetUserString('AIRole')!='slab_finish_200':continue
 rs=sorted([r for r in rr if r.get('kind')=='old-border'and r['source']==str(a.ObjectId)],key=lambda r:-r['area'])
 for r in rs[1:]:
  face=G.Brep.CreatePlanarBreps(srcids[r['id']].Geometry,.01);assert face and len(face)==1;g=extrusion(face[0].Faces[0]);aa=Rhino.DocObjects.ObjectAttributes();aa.LayerIndex=0;aa.SetUserString('AIFloor','RF');aa.SetUserString('Kind','existing roof well');aa.SetUserString('BoundaryID',r['id']);out.Objects.AddBrep(g,aa);records.append({'floor':'RF','area_m2':r['area']/1e6,'boundary_id':r['id']})
assert out.Write(R+'preserved-voids.3dm',8);json.dump(records,open(R+'preserved-voids.json','w'),ensure_ascii=False,indent=2);result={'regions':len(records),'area_m2_by_floor':{f:sum(r['area_m2']for r in records if r['floor']==f)for f in parts}}
