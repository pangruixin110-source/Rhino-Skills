import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/';f=Rhino.FileIO.File3dm.Read('.//artifacts/south-stairs-20261118/邮件原件-只读备份.3dm');rows=[];out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;l=Rhino.DocObjects.Layer();l.Name='original-slabs';out.Layers.Add(l)
for o in f.Objects:
 a=o.Attributes;role=a.GetUserString('AIRole')
 if role!='slab_finish_200':continue
 b=o.Geometry.ToBrep()if isinstance(o.Geometry,G.Extrusion)else o.Geometry;face=max((f for f in b.Faces if f.IsPlanar(.01)and abs(f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid).Z)>.999),key=lambda f:f.GetBoundingBox(True).Center.Z);flat=face.DuplicateFace(False);flat.Transform(G.Transform.Translation(0,0,-flat.GetBoundingBox(True).Center.Z));aa=a.Duplicate();aa.LayerIndex=0;out.Objects.Add(flat,aa);am=G.AreaMassProperties.Compute(face);rows.append({'id':str(a.ObjectId),'floor':a.GetUserString('AIFloor'),'area_m2':am.Area/1e6,'loops':face.Loops.Count})
assert out.Write(R+'prestairs-faces.3dm',8);json.dump(rows,open(R+'prestairs.json','w'),indent=2);result=rows
