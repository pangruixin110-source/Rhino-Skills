import Rhino,System,json,clr
clr.AddReference('Grasshopper');import Grasshopper as GH
R='.//artifacts/south-dorm-20261123/';J=json.load(open(R+'build-report.json'));assert json.load(open(R+'qa-report.json'))['passed'];f=Rhino.FileIO.File3dm.Read(J['full']);lu={str(o.Attributes.ObjectId):o for o in f.Objects};remove={r['id']for r in J['removed']}|{r['old_id']for r in J['floor_changes']}
for sid in remove:
 oid=System.Guid(sid);assert doc.Objects.FindId(oid);doc.Objects.Show(oid,True);doc.Objects.Unlock(oid,True);assert doc.Objects.Delete(oid,True)
for r in J['moved']:
 o=lu[r['id']];oid=System.Guid(r['id']);assert doc.Objects.Replace(oid,o.Geometry.Duplicate());assert doc.Objects.ModifyAttributes(oid,o.Attributes.Duplicate(),True)
for r in J['added']:
 o=lu[r['id']];a=o.Attributes.Duplicate();a.RemoveFromAllGroups();assert doc.Objects.FindId(a.ObjectId)is None;assert str(doc.Objects.Add(o.Geometry.Duplicate(),a))==r['id']
for gd in GH.Instances.DocumentServer:
 if (gd.FilePath or'').startswith(R):gd.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
doc.Views.Redraw();json.dump({'serial':doc.RuntimeSerialNumber},open(R+'result-session.json','w'));result={'removed':len(remove),'moved':len(J['moved']),'added':len(J['added']),'ready':True}
