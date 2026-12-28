import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';ids=json.load(open(r+'generated-ids.json'))
for sid in ids:doc.Objects.Show(System.Guid(sid),True)
for sid in json.load(open(r+'capture-hidden.json')):
 o=doc.Objects.FindId(System.Guid(sid))
 if o:doc.Objects.Show(o.Id,True)
tl=next(l for l in doc.Layers if l.FullPath.lower()=='ref::text');tl.IsVisible=False;tl.SetPersistentVisibility(False);doc.Layers.Modify(tl,tl.Index,True)
doc.Objects.UnselectAll();bb=G.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb);doc.Views.Redraw()
path='.//南方某小学/20261105-多层建模-第4次修改.3dm';assert not os.path.exists(path);opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=8;ok=doc.WriteFile(path,opts);assert ok
json.dump({'path':path,'objects':len(ids),'text_visible':tl.IsVisible,'write':ok},open(r+'saved.json','w'),ensure_ascii=False,indent=2);result={'path':path,'write':ok}
