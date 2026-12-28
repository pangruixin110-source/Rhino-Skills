import Rhino,json,System
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';rows=[]
for sid in ['9be4c3fb-0f80-4dab-b2e0-a90dc804960f','c5373b00-114e-4f76-8028-48e9b2599828','323ae0a9-89ba-4d5a-98b5-6e95654350be']:
 g=doc.Objects.FindId(System.Guid(sid)).Geometry;bs=G.Brep.CreatePlanarBreps(list(g.Get3dCurves(True))+list(g.Get3dCurves(False)),.01);rows.append({'id':sid,'area':sum(G.AreaMassProperties.Compute(b).Area for b in bs),'faces':len(bs),'loops':[b.Loops.Count for b in bs]})
result=rows
