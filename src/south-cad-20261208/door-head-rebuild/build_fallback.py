import Rhino, System, json, traceback
from pathlib import Path
G=Rhino.Geometry
W=Path('.//artifacts/south-cad-20261208/door-head-rebuild')
env={}
exec((W/'build_walls.py').read_text().split('for fl,plan in P.items():')[0],env)
P=env['P']
q=json.loads((W/'native-wall-report.json').read_text())
out=Rhino.FileIO.File3dm()
report=[]
for error in q['failures']:
 fl=error['floor'];idx=error['index'];row=P[fl]['components'][idx]
 for lv in row['component']['levels']:
  for pi,p in enumerate(lv['polygons']):
   try:
    z=lv['z0'];dz=lv['z1']-z
    c=[env['ringcurve'](ps,z,row['arcs']) for ps in [p['outer']]+p['holes']]
    area=G.AreaMassProperties.Compute(c[0]).Area-sum(G.AreaMassProperties.Compute(h).Area for h in c[1:])
    if area<.001:
     report.append({'floor':fl,'component':idx,'z':z,'profile':pi,'tiny_area_mm2':area});continue
    faces=G.Brep.CreatePlanarBreps(c,.00001)
    assert faces and len(faces)==1
    b=faces[0].Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,dz)),True)
    assert b and b.IsValid and b.IsSolid
    v=abs(G.VolumeMassProperties.Compute(b).Volume)
    assert abs(v-area*dz)<max(.01,v*1e-7)
    if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
    assert b.Transform(G.Transform.Translation(*row['origin']))
    a=Rhino.DocObjects.ObjectAttributes();a.Name=f'{fl}-新墙-{idx}-{z}-{pi}'
    for k,val in dict(AIRun='south-door-head-20261209',AIRole='wall_solid',AIFloor=fl,BuildingZone='Teaching',WallComponent=idx,FloorBase=P[fl]['z'],SourceCADMailUID=189,WallMethod='continuous head bands').items():a.SetUserString(k,str(val))
    oid=out.Objects.AddBrep(b,a); assert oid!=System.Guid.Empty
    report.append({'floor':fl,'component':idx,'z':z,'profile':pi,'id':str(oid),'volume':v})
   except Exception as e:
    report.append({'floor':fl,'component':idx,'z':lv['z0'],'profile':pi,'error':traceback.format_exc()})
assert out.Write(str(W/'wall-fallback.3dm'),8)
(W/'fallback-report.json').write_text(json.dumps(report,indent=2))
result={'solids':sum('id' in r for r in report),'errors':[r for r in report if 'error' in r]}
