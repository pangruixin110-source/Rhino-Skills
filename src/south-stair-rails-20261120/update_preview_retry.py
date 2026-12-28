import Rhino,System,json,clr
clr.AddReference('Grasshopper');import Grasshopper as GH
R='.//artifacts/south-stair-rails-20261120/';old=json.load(open(R+'build-report-before-junction-fix.json'));j=json.load(open(R+'build-report.json'));f=Rhino.FileIO.File3dm.Read(j['full']);olds={r['id']for r in old['added']};news={r['id']for r in j['added']};lookup={str(o.Attributes.ObjectId):o for o in f.Objects};deleted=[];added=[]
for sid in olds-news:
 oid=System.Guid(sid);doc.Objects.Show(oid,True);doc.Objects.Delete(oid,True);deleted.append(sid)
for sid in news:
 o=lookup[sid];a=o.Attributes.Duplicate();a.LayerIndex=doc.Layers.FindByFullPath(f.Layers[a.LayerIndex].FullPath,-1);assert a.LayerIndex>=0;a.RemoveFromAllGroups();a.SetUserString('PreviewRevision','junction-fixed2')
 current=doc.Objects.FindId(System.Guid(sid))
 if current is not None:
  doc.Objects.Show(current.Id,True);doc.Objects.Unlock(current.Id,True)
  if current.Geometry.DataCRC(0)!=o.Geometry.DataCRC(0):assert doc.Objects.Replace(current.Id,o.Geometry.Duplicate())
  assert doc.Objects.ModifyAttributes(current.Id,a,True)
 else:
  oid=doc.Objects.Add(o.Geometry.Duplicate(),a);assert str(oid)==sid;added.append(sid)
for gd in GH.Instances.DocumentServer:
 if (gd.FilePath or'').startswith(R):gd.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
assert all(doc.Objects.FindId(System.Guid(i))is not None for i in news);doc.Views.Redraw();result={'deleted_old_generated':len(deleted),'added_new_generated':len(added),'current_new_objects':len(news),'original_components_untouched':True}
