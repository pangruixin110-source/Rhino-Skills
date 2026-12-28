import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';src=open(R+'build_walls.py').read().split('for fl,plan in P.items():')[0];exec(src);row=next(r for r in P['3F']['components']if r['index']==0);p=row['component']['caps'][-1]['polygons'][0];records=[]
for typ in['polyline','polycurve']:
 cs=[G.PolylineCurve([G.Point3d(x,y,0)for x,y in q])if typ=='polyline'else ringcurve(q,0,[])for q in[p['outer']]+p['holes']];bs=G.Brep.CreatePlanarBreps(cs,.000001)
 records.append({'type':typ,'input_loops':len(cs),'curves':[{'orientation':str(c.ClosedCurveOrientation(G.Vector3d.ZAxis)),'area':G.AreaMassProperties.Compute(c).Area}for c in cs],'breps':[{'faces':b.Faces.Count,'loops':[(str(l.LoopType),G.AreaMassProperties.Compute(l.To3dCurve()).Area)for l in b.Loops],'area':G.AreaMassProperties.Compute(b).Area}for b in bs]})
result={'records':records,'loop_api':[str(m)for m in bs[0].Loops.GetType().GetMethods()if m.Name=='AddPlanarFaceLoop']}
json.dump(result,open(R+'cap-test.json','w'),indent=2)
