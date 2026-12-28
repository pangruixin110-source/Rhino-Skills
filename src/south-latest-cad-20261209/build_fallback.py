import Rhino,System,json,traceback
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-latest-cad-20261209')
env={}
exec((W/'build_walls.py').read_text().split('for fl,plan in P.items():')[0],env)
out=Rhino.FileIO.File3dm()
report=[]
for row in json.loads((W/'fallback-input.json').read_text()):
 r={k:row[k] for k in ('floor','component','z','profile')}
 failures=[]
 if row['area']<.025:
  report.append(dict(**r,ids=[],discarded_area_mm2=row['area'],reason='below document tolerance sliver'))
  continue
 for opt in row['options']:
  try:
   z,dz=row['z'],row['dz'];parts=[]
   for p in opt['polys']:
    curves=[env['ringcurve'](ps,z,row['arcs'] if opt['step']<=.001 else []) for ps in [p['outer']]+p['holes']]
    bs=G.Brep.CreatePlanarBreps(curves[0],.001)
    assert bs and len(bs)==1
    face=bs[0]
    for c in curves[1:]:assert face.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[c]) is not None
    face.Compact()
    assert face.IsValid
    b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,dz)),True)
    assert b and b.IsValid and b.IsSolid
    vol=abs(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume)
    area=G.AreaMassProperties.Compute(face).Area
    assert abs(vol-area*dz)<max(.03,vol*3e-6),(vol,area*dz)
    if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
    assert b.Transform(G.Transform.Translation(*row['origin']))
    parts.append(b)
   assert parts or row['area']<.01
   ids=[]
   for b in parts:
    a=Rhino.DocObjects.ObjectAttributes();a.Name=f"{r['floor']}-CAD原位墙-{r['component']}-{z}-{r['profile']}"
    for k,val in dict(AIRun='south-latest-cad-20261209',AIRole='wall_solid',AIFloor=r['floor'],BuildingZone='Teaching',WallComponent=r['component'],FloorBase=row['origin'][2],SourceCADMailUID=191).items():a.SetUserString(k,str(val))
    oid=out.Objects.AddBrep(b,a);assert oid!=System.Guid.Empty;ids.append(str(oid))
   r.update(ids=ids,grid=opt['step'],symmetric_difference_mm2=opt['delta']);break
  except Exception as e:
   failures.append(traceback.format_exc())
 if 'ids' not in r:r['failures']=failures
 report.append(r)
assert out.Write(str(W/'wall-fallback.3dm'),8)
(W/'fallback-report.json').write_text(json.dumps(report,indent=2))
result=dict(solid_count=sum(len(r.get('ids',[])) for r in report),failures=[r for r in report if 'failures' in r])
print(json.dumps(result))
