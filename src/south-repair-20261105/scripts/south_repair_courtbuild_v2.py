import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-repair-20261105/';p=json.load(open(r+'courtyard-patches.json'));pending=[]
for f,d in p.items():
 li=next(l.Index for l in doc.Layers if l.FullPath=='AI建模::'+f+'::0-楼板线');z=d['base']
 for poly in d['patches']:
  for role,z0,thick in [('slab_finish_200',z,-200),('slab_structure_100',z-200,-100)]:
   cv=lambda ps:G.PolylineCurve([G.Point3d(x,y,z0) for x,y in ps]);fs=G.Brep.CreatePlanarBreps([cv(poly['outer'])]+[cv(h) for h in poly['holes']],.01)
   if not fs:raise Exception('Court patch planar failed')
   for face in fs:
    b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,thick)),True)
    if not b.IsValid or not b.IsSolid:raise Exception('Court patch invalid')
    a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li;a.Name=role
    for k,v in {'AIRun':'south-repair-20261105','AIRole':role,'AIFloor':f,'AIRevision':'2','RepairPart':'north_courtyard_edge','RepairBasis':d['basis']}.items():a.SetUserString(k,v)
    pending.append((b,a))
oldids=[o.Id for o in doc.Objects if o.Attributes.GetUserString('AIRun')=='south-repair-20261105' and o.Attributes.GetUserString('RepairPart')=='north_courtyard_edge']
for oid in oldids:
 doc.Objects.Show(oid,True)
 if not doc.Objects.Delete(oid,True):raise Exception('Failed replacing court patch')
ids=[]
for b,a in pending:ids.append(str(doc.Objects.AddBrep(b,a)))
report=json.load(open(r+'build-report.json'));report['created_ids']=[sid for sid in report['created_ids'] if sid not in [str(x) for x in oldids]]+ids;report['counts']['slab_finish_200']+=(len(ids)-len(oldids))//2;report['counts']['slab_structure_100']+=(len(ids)-len(oldids))//2;report['added_objects']+=len(ids)-len(oldids);json.dump(report,open(r+'build-report.json','w'),indent=2);result={'added_courtyard_objects':len(ids),'total_added':report['added_objects']};doc.Views.Redraw()
