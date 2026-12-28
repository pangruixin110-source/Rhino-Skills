import Rhino,json
G=Rhino.Geometry;R='.//artifacts/south-stairs-rebuild-20261118/';O=R.replace('stairs-rebuild','stairs-all');p=json.load(open(O+'package.json'))['model'];f=Rhino.FileIO.File3dm.Read(p);J=json.load(open(O+'build-report.json'));ids=set(J['new_stair_ids']+J['retained_5f_stairs']);rows=[]
for o in f.Objects:
 if str(o.Attributes.ObjectId)not in ids:continue
 b=o.Geometry;faces=[]
 for face in b.Faces:
  ok,pl=face.TryGetPlane(.01)
  if ok:
   am=G.AreaMassProperties.Compute(face);faces.append({'i':face.FaceIndex,'area':am.Area,'centroid':[am.Centroid.X,am.Centroid.Y,am.Centroid.Z],'normal':[pl.Normal.X,pl.Normal.Y,pl.Normal.Z]})
 rows.append({'id':str(o.Attributes.ObjectId),'name':o.Attributes.Name,'core':o.Attributes.GetUserString('StairCore'),'faces':b.Faces.Count,'planar':faces,'volume':G.VolumeMassProperties.Compute(b).Volume,'wire_density':o.Attributes.WireDensity})
json.dump(rows,open(R+'original-stair-survey.json','w'),ensure_ascii=False,indent=2);result={'solids':len(rows),'example':rows[0]}
