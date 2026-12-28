import Rhino,json,importlib.util
G=Rhino.Geometry;W='.//artifacts/south-windows-20261125/';P=json.load(open(W+'plan.json'));c=P['components'][6]['component'];faces=[]
def cv(r,z):return G.PolylineCurve([G.Point3d(x,y,z)for x,y in r])
for lv in c['levels']:
 for p in lv['polygons']:
  for r in [p['outer']]+p['holes']:
   for s in cv(r,lv['z0']).DuplicateSegments():faces.append(G.Surface.CreateExtrusion(s,G.Vector3d(0,0,lv['z1']-lv['z0'])).ToBrep())
for cap in c['caps']:
 for p in cap['polygons']:faces.extend(G.Brep.CreatePlanarBreps([cv(r,cap['z'])for r in [p['outer']]+p['holes']],.001))
rows=[]
for tol in [.01,.001,.0001]:
 bs=G.Brep.JoinBreps(faces,tol)
 for b in bs:
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 before=sum(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume for b in bs)
 for b in bs:b.MergeCoplanarFaces(tol)
 after=sum(G.VolumeMassProperties.Compute(b,True,False,False,False).Volume for b in bs);rows.append({'tol':tol,'solids':len(bs),'before_volume':before,'after_volume':after,'expected':c['expected_volume'],'before_error':before-c['expected_volume'],'after_error':after-c['expected_volume'],'faces':sum(b.Faces.Count for b in bs)})
result=rows;json.dump(rows,open(W+'diagnosis.json','w'),indent=2)
