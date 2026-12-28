import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';ids=json.load(open(r+'generated-ids.json'))
for sid in ids:doc.Objects.Show(System.Guid(sid),True)
for sid in json.load(open(r+'capture-hidden.json')):
 o=doc.Objects.FindId(System.Guid(sid))
 if o is not None:doc.Objects.Show(o.Id,True)
tl=next(l for l in doc.Layers if l.FullPath.lower()=='ref::text');tl.IsVisible=False;tl.SetPersistentVisibility(False);doc.Layers.Modify(tl,tl.Index,True)
doc.Objects.UnselectAll();bbox=G.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);bbox.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bbox.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bbox);doc.Views.Redraw()
path=r+'20261105-多层建模-第1次修改.3dm';assert not os.path.exists(path)
ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-SaveAs "'+path+'" _Enter',False)
result={'save':ok,'exists':os.path.exists(path),'path':doc.Path,'modified':doc.Modified,'selected':len(list(doc.Objects.GetSelectedObjects(False,False))),'bbox':[[bbox.Min.X,bbox.Min.Y,bbox.Min.Z],[bbox.Max.X,bbox.Max.Y,bbox.Max.Z]]}
