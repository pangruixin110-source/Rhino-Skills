import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/';F=next(f for f in json.load(open(R+'frame-plan.json'))if f['floor']=='4F');c=Rhino.FileIO.File3dm.Read(R+'boundary-curves.3dm');lu={str(o.Attributes.ObjectId):o for o in c.Objects};cs=[]
for sid in F['curves']:
 q=lu[sid].Geometry.DuplicateCurve();q.Transform(G.Transform.Translation(*F['offset'],0));cs.append(q)
fs=G.Brep.CreatePlanarBreps(cs,.01);bs=[]
for f in fs:
 q=f.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,1000)),True)
 if q.SolidOrientation==G.BrepSolidOrientation.Inward:q.Flip()
 bs.append(q)
result={'inputs':[{'area':abs(G.VolumeMassProperties.Compute(b).Volume)/1e9,'bbox':[list(b.GetBoundingBox(True).Min),list(b.GetBoundingBox(True).Max)]}for b in bs],'unions':[]}
for t in [.1,.01,.001,.0001]:
 us=G.Brep.CreateBooleanUnion(bs,t);result['unions'].append({'tolerance':t,'count':len(us)if us is not None else None,'areas':[abs(G.VolumeMassProperties.Compute(b).Volume)/1e9 for b in us]if us else[],'valid':[b.IsValid for b in us]if us else[]})
json.dump(result,open(R+'union-probe.json','w'),indent=2)
