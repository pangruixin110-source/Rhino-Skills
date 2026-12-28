import Rhino,System,json
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'connection-plans.json').read_text());O=Rhino.FileIO.File3dm();R=[];tol=.001
ar=lambda b:G.AreaMassProperties.Compute(b).Area

def add(b,key,floor,role):
 assert b.IsValid and b.IsSolid and not b.DuplicateNakedEdgeCurves(True,True),(key,'validsolid');a=Rhino.DocObjects.ObjectAttributes();a.Name=key
 for k,v in {'AIRun':'south-gf-2f-curved-20261127','AIRole':role,'AIFloor':floor,'SourceCADMailUID':'180','Thickness':'120'}.items():a.SetUserString(k,v)
 sid=O.Objects.AddBrep(b,a);R.append({'id':str(sid),'key':key,'floor':floor,'role':role,'name':key,'volume':abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)})
for floor,r in J['walls'].items():
 for k,p in enumerate(r['polygons']):
  curves=[G.PolylineCurve([G.Point3d(x,y,r['bottom'])for x,y in ring])for ring in[p['outer']]+p['holes']];fs=G.Brep.CreatePlanarBreps(System.Array[G.Curve](curves),tol);assert len(fs)==1;f=fs[0];b=f.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,r['top']-r['bottom'])),True);vol=abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume);assert abs(vol-ar(f)*(r['top']-r['bottom']))<max(1,vol*1e-8);add(b,floor+'-共边封口墙-'+str(k),floor,'raised_slab_closure')
for r in J['ramps']:
 ps=r['outer'];top=G.Brep.CreateFromCornerPoints(*[G.Point3d(*p)for p in ps[:4]],tol);assert top and top.IsValid;bottom=top.DuplicateBrep();bottom.Transform(G.Transform.Translation(0,0,-120));faces=[top,bottom]
 for a,b in zip(ps,ps[1:]):faces.append(G.Brep.CreateFromCornerPoints(G.Point3d(*a),G.Point3d(*b),G.Point3d(b[0],b[1],b[2]-120),G.Point3d(a[0],a[1],a[2]-120),tol))
 bs=G.Brep.JoinBreps(faces,tol);assert len(bs)==1;add(bs[0],r['key'],r['floor'],'landscape_ramp')
assert O.Write(str(W/'new-connections.3dm'),8);(W/'connection-build-report.json').write_text(json.dumps({'objects':R},ensure_ascii=False,indent=2));print('Builtclosurewalls/ramp',len(R))
