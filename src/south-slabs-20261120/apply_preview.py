import Rhino,System,json
R='.//artifacts/south-slabs-20261120/';J=json.load(open(R+'build-report.json'));Q=json.load(open(R+'qa-report.json'));assert Q['passed'];f=Rhino.FileIO.File3dm.Read(J['path']);lu={str(o.Attributes.ObjectId):o for o in f.Objects}
for sid in J['removed']:
 oid=System.Guid(sid);o=doc.Objects.FindId(oid);assert o is not None and o.Attributes.GetUserString('AIRole')in ['slab_finish_200','slab_structure_100'];doc.Objects.Show(oid,True);doc.Objects.Unlock(oid,True);assert doc.Objects.Delete(oid,True)
for r in J['added']:
 o=lu[r['id']];assert doc.Objects.FindId(o.Attributes.ObjectId)is None;oid=doc.Objects.Add(o.Geometry.Duplicate(),o.Attributes.Duplicate());assert str(oid)==r['id']
doc.Views.Redraw();json.dump({'serial':doc.RuntimeSerialNumber},open(R+'result-session.json','w'));result={'replaced_old':len(J['removed']),'added_new':len(J['added']),'preview_ready':True}
