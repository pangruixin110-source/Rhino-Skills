import Rhino,System,json,importlib.util,math
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-2f-raised-playground-20261126');J=json.loads((W/'connection-plans.json').read_text());out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;report=[]
spec=importlib.util.spec_from_file_location('kernel','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
def add(b,key,role,z0,z1):
 assert b.IsValid;a=Rhino.DocObjects.ObjectAttributes();a.ObjectId=System.Guid.NewGuid();a.Name='2F-'+key;a.WireDensity=-1
 for k,v in {'AIRun':'south-raised-playground-20261126','AIRole':role,'AIFloor':'2F','LowerElevation':str(z0),'UpperElevation':str(z1),'SourceCADMailUID':'177'}.items():a.SetUserString(k,v)
 sid=out.Objects.AddBrep(b,a);report.append({'id':str(sid),'key':key,'role':role,'solid':b.IsSolid,'faces':b.Faces.Count,'bbox':[list(b.GetBoundingBox(True).Min),list(b.GetBoundingBox(True).Max)]})
for key in ['south','middle','north','long']:
 p=J[key];bs=[];a0=0
 for f in p['faces']:
  cv=G.PolylineCurve([G.Point3d(*q)for q in f['outer']]);b=G.Brep.CreatePlanarBreps(cv,.001);assert b and len(b)==1 and b[0].IsValid,(key,f);bs.extend(b);a0+=G.AreaMassProperties.Compute(b[0]).Area
 joined=G.Brep.JoinBreps(bs,.001);assert joined and all(b.IsValid and not b.IsSolid for b in joined);a1=sum(G.AreaMassProperties.Compute(b).Area for b in joined);assert abs(a0-a1)<.1
 for i,b in enumerate(joined):add(b,key+'-开放踏面踢面-'+str(i),'landscape_stair_surface',p['lower'],p['upper'])
p=J['ramp'];cv=G.PolylineCurve([G.Point3d(*q)for q in p['outer']]);f=G.Brep.CreatePlanarBreps(cv,.001);assert f and len(f)==1;b=f[0].Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,-120)),True);assert b.IsValid and b.IsSolid
if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
add(b,'6000长坡道-120mm坡板','landscape_ramp',4800,5400)
p=J['closure_walls'];vol0=0;vol1=0
for i,poly in enumerate(p['polygons']):
 cap,qa=K.create_planar_cap(poly,4800,.00001);b=cap.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,480)),True);assert b.IsValid and b.IsSolid
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 expected=qa['area']*480;vol=abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume);assert abs(expected-vol)<max(1,expected*1e-8);vol0+=expected;vol1+=vol;add(b,'共边升板封口墙-'+str(i),'raised_slab_closure',4800,5280)
assert out.Write(str(W/'2F-final-connections.3dm'),8);(W/'connection-build-report.json').write_text(json.dumps({'records':report,'wall_expected_volume':vol0,'wall_volume':vol1},ensure_ascii=False,indent=2));print({'records':report,'walls_volume':vol1})
