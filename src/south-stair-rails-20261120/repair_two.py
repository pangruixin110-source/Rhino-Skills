import Rhino,System,json,os,shutil
G=Rhino.Geometry;R='.//artifacts/south-stair-rails-20261120/';J=json.load(open(R+'handrail-report.json'));shutil.copy2(R+'handrail-report.json',R+'handrail-report-before-junction-fix.json');f=Rhino.FileIO.File3dm.Read(J['path']);source=Rhino.FileIO.File3dm.Read(J['path']);lookup={str(o.Attributes.ObjectId):o for o in source.Objects};sample=Rhino.FileIO.File3dm.Read(R+'20261120 楼梯栏杆制作.3dm');profile=next(o.Geometry for o in sample.Objects if sample.Layers[o.Attributes.LayerIndex].FullPath=='扶手截面线');ref=G.Plane(profile.GetBoundingBox(True).Center,G.Vector3d.XAxis,G.Vector3d.ZAxis)
for a in J['records']:
 if a['index']not in [27,63]:continue
 ps=a['points'];del ps[2 if a['index']==27 else 0];pts=[G.Point3d(*p)for p in ps];rail=G.PolylineCurve(pts);v=pts[1]-pts[0];side=G.Vector3d(v.Y,-v.X,0);side.Unitize();pr=profile.DuplicateCurve();pr.Transform(G.Transform.PlaneToPlane(ref,G.Plane(pts[0],side,G.Vector3d.ZAxis)));bs=G.Brep.CreateFromSweep(rail,pr,False,.01);assert bs and len(bs)==1
 g=bs[0].CapPlanarHoles(.01);assert g.IsValid and g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True)or[])
 at=lookup[a['ids'][0]].Attributes.Duplicate();at.ObjectId=System.Guid.NewGuid();at.SetUserString('JunctionRevision','removed short reversal,20261120')
 for sid in a['ids']:assert f.Objects.Delete(System.Guid(sid))
 f.Objects.Add(g,at);a['ids']=[str(at.ObjectId)];ca=lookup[a['curve_id']].Attributes.Duplicate();assert f.Objects.Delete(ca.ObjectId);f.Objects.AddCurve(rail,ca);a['length']=rail.GetLength();a['junction_repaired']=True
p=R+'扶手扫略-接头修顺.3dm';assert not os.path.exists(p);assert f.Write(p,8);J['path']=p;J['handrail_count']=sum(len(a['ids'])for a in J['records']);json.dump(J,open(R+'handrail-report.json','w'),ensure_ascii=False,indent=2);result={'paths':J['paths'],'solids':J['handrail_count'],'junctions_fixed':[27,63]}
