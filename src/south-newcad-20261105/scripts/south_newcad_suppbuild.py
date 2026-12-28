import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';p=json.load(open(r+'slab-supplements.json'));pending=[]
for f,d in p.items():
 li=next(l.Index for l in doc.Layers if l.FullPath=='AI建模::'+f+'::0-楼板线');z=d['base']
 for poly in d['patches']:
  for role,zz,height in [('slab_finish_200',z,-200),('slab_structure_100',z-200,-100)]:
   cv=lambda ps:G.PolylineCurve([G.Point3d(x,y,zz) for x,y in ps]);fs=G.Brep.CreatePlanarBreps([cv(poly['outer'])]+[cv(h) for h in poly['holes']],.01)
   if not fs:raise Exception('Supplement cap failed')
   for face in fs:
    b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,height)),True)
    if not b.IsValid or not b.IsSolid or len(b.DuplicateNakedEdgeCurves(True,True) or []):raise Exception('Supplement invalid')
    a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li;a.Name=role
    for k,v in {'AIRun':'south-newcad-20261105','AIFloor':f,'AIRole':role,'AIRevision':'3','RepairPart':'same_floor_balcony_walkway','ContourBasis':d['basis'],'SourceCADSHA256':'05e54d5c8b5950241c3a3fb1039484b9c9e0c1de9cde58c7e91bb8ffef4831ea'}.items():a.SetUserString(k,v)
    pending.append((b,a))
ids=[]
for b,a in pending:
 oid=doc.Objects.AddBrep(b,a)
 if oid==System.Guid.Empty:raise Exception('Supplement add failed')
 ids.append(str(oid))
merge=json.load(open(r+'merge-report.json'));merge['created_ids']+=ids;merge['added']+=len(ids);merge['counts']['slab_finish_200']+=len(ids)//2;merge['counts']['slab_structure_100']+=len(ids)//2;json.dump(merge,open(r+'merge-report.json','w'),ensure_ascii=False,indent=2)
qa=json.load(open(r+'parts-report.json'));json.dump(qa,open(r+'parts-report-before-supplements.json','w'),ensure_ascii=False,indent=2)
for q in qa['slab_qa']:
 if q['floor'] in p:q['source_contour_area_m2']=q['area_m2'];q['area_m2']+=p[q['floor']]['added_area_m2'];q['supplement_area_m2']=p[q['floor']]['added_area_m2']
json.dump(qa,open(r+'parts-report.json','w'),ensure_ascii=False,indent=2);result={'supplement_objects':len(ids),'new_total_model_expected':1742-21+merge['added'],'areas_m2':{f:d['added_area_m2'] for f,d in p.items()}};doc.Views.Redraw()
