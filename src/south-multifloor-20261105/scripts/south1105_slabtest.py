import Rhino,json
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True;objs=[o for o in doc.Objects.GetObjectList(settings) if o.Attributes.GetUserString('AIRun')=='south-multifloor-20261105'];rows=[];fails=[]
for o in objs:
 role=o.Attributes.GetUserString('AIRole')
 if role not in ['slab_finish_200','slab_structure_100']:continue
 g=o.Geometry;f=o.Attributes.GetUserString('AIFloor');t=200 if role=='slab_finish_200' else 100;bb=g.GetBoundingBox(True);target=next(face for face in g.Faces if face.IsPlanar(.01) and abs(face.GetBoundingBox(True).Max.Z-bb.Max.Z)<.01 and abs(face.GetBoundingBox(True).Min.Z-bb.Max.Z)<.01);area=G.AreaMassProperties.Compute(target).Area;vol=abs(G.VolumeMassProperties.Compute(g).Volume)
 if abs(vol-area*t)>max(1,area*t*1e-7):fails.append(str(o.Id))
 rows.append({'floor':f,'role':role,'area_m2':area/1e6,'thickness':t,'holes':target.Loops.Count-1,'volume_m3':vol/1e9})
report={'slabs':rows,'failures':fails};json.dump(report,open(r+'slab-verification.json','w'),indent=2);result=report
