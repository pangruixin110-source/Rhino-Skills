import Rhino,System,json
W='.//artifacts/south-dorm-fix-20261123/';J=json.load(open(W+'build-report.json'));f=Rhino.FileIO.File3dm.Read(J['full']);lu={str(o.Attributes.ObjectId):o for o in f.Objects};ids=set(r['id']for r in J['changed_attributes']);walls=set(J['walls']);new=set(r['id']for r in J['added'])
for l in f.Layers:
 if not any(x.Id==l.Id for x in doc.Layers):assert doc.Layers.Add(l)>=0
for sid in ids:
 o=lu[sid];oid=System.Guid(sid)
 if sid in walls:assert doc.Objects.Replace(oid,o.Geometry.Duplicate())
 assert doc.Objects.ModifyAttributes(oid,o.Attributes.Duplicate(),True)
for sid in new:
 o=lu[sid];assert doc.Objects.Add(o.Geometry.Duplicate(),o.Attributes.Duplicate())==o.Attributes.ObjectId
for sid in walls:
 o=doc.Objects.FindId(System.Guid(sid));assert o.Geometry.IsSolid and all(ff.IsPlanar(.01)for ff in o.Geometry.Faces)
doc.Views.Redraw();result={'serial':doc.RuntimeSerialNumber,'objects':doc.Objects.Count,'added':len(new),'regrouped':len(ids)}
