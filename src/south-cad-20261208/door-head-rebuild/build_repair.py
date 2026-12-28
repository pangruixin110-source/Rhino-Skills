import Rhino,System,json,traceback
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-cad-20261208/door-head-rebuild')
env={}
exec((W/'build_walls.py').read_text().split('for fl,plan in P.items():')[0],env)
out=Rhino.FileIO.File3dm()
report=[]
for row in json.loads((W/'repair-profiles.json').read_text()):
 r={k:row[k] for k in ('floor','component','z','profile')}
 failures=[]
 for opt in row['options']:
  try:
   z,dz=row['z'],row['dz'];parts=[]
   for p in opt['polys']:
    curves=[env['ringcurve'](ps,z,[] if opt['grid']>.001 else row['arcs']) for ps in [p['outer']]+p['holes']]
    bs=G.Brep.CreatePlanarBreps(curves[0],.001)
    assert bs and len(bs)==1
    face=bs[0]
    for c in curves[1:]:assert face.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[c]) is not None
    face.Compact()
    assert face.IsValid
    b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,dz)),True)
    assert b and b.IsValid and b.IsSolid
    v=abs(G.VolumeMassProperties.Compute(b).Volume)
    area=G.AreaMassProperties.Compute(face).Area
    assert abs(v-area*dz)<max(.03,v*3e-6),(v,area*dz)
    if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
    assert b.Transform(G.Transform.Translation(*row['origin']))
    parts.append(b)
   ids=[]
   for b in parts:
    a=Rhino.DocObjects.ObjectAttributes();a.Name=f"{r['floor']}-新墙修复-{r['component']}-{z}-{r['profile']}"
    for k,val in dict(AIRun='south-door-head-20261209',AIRole='wall_solid',AIFloor=r['floor'],BuildingZone='Teaching',WallComponent=r['component'],FloorBase=row['origin'][2],SourceCADMailUID=189).items():a.SetUserString(k,str(val))
    oid=out.Objects.AddBrep(b,a); assert oid!=System.Guid.Empty
    ids.append(str(oid))
   r.update(ids=ids,grid=opt['grid'],symmetric_difference_mm2=opt['difference']);break
  except Exception as e:
   failures.append(str(e) or traceback.format_exc().splitlines()[-2])
 if 'ids' not in r:r['failures']=failures
 report.append(r)
assert out.Write(str(W/'wall-repair.3dm'),8)
(W/'repair-report.json').write_text(json.dumps(report,indent=2))
result=report
