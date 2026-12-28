import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';exec(open(R+'build_walls.py').read().split('for fl,plan in P.items():')[0]);row=P['3F']['components'][0];p=row['component']['caps'][-1]['polygons'][0];cs=[ringcurve(q,0,[])for q in[p['outer']]+p['holes']];b=G.Brep.CreatePlanarBreps(cs[0],.000001)[0]
for c in cs[1:]:assert b.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[c])
b.Compact();result={'valid':b.IsValidWithLog(),'area':G.AreaMassProperties.Compute(b).Area,'expected':G.AreaMassProperties.Compute(cs[0]).Area-sum(G.AreaMassProperties.Compute(c).Area for c in cs[1:]),'loops':b.Loops.Count};json.dump(result,open(R+'explicit-cap-test.json','w'),indent=2)
