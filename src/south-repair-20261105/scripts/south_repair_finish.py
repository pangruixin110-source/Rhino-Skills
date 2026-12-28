import Rhino,System,json,os
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-repair-20261105/';ids=json.load(open(r+'generated-ids.json'))
for sid in ids:doc.Objects.Show(System.Guid(sid),True)
for sid in json.load(open(r+'capture-hidden.json')):
 o=doc.Objects.FindId(System.Guid(sid))
 if o is not None:doc.Objects.Show(o.Id,True)
tl=next(l for l in doc.Layers if l.FullPath.lower()=='ref::text');tl.IsVisible=False;tl.SetPersistentVisibility(False);doc.Layers.Modify(tl,tl.Index,True)
# Original geometry, layer, and hidden state must match the opened first revision.
baseline=json.load(open(r+'baseline.json'));bad=[]
for row in baseline:
 o=doc.Objects.FindId(System.Guid(row['id']))
 if o is None or o.Geometry.DataCRC(0)!=row['crc'] or o.Attributes.LayerIndex!=row['layer'] or o.IsHidden!=row['hidden']:bad.append(row['id'])
if bad:raise Exception('Original baseline changed '+str(bad[:5]))
doc.Objects.UnselectAll();bbox=G.BoundingBox.Empty;objs=[]
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);bbox.Union(o.Geometry.GetBoundingBox(True));objs.append(o)
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bbox.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bbox);doc.Views.Redraw()
path=r+'20261105-多层建模-第2次修改.3dm';assert not os.path.exists(path)
ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-SaveAs "'+path+'" _Enter',False)
report={'save':ok,'exists':os.path.exists(path),'path':doc.Path,'modified':doc.Modified,'total_model_objects':len(ids),'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in objs)),'original_objects_preserved':len(baseline),'bbox':[[bbox.Min.X,bbox.Min.Y,bbox.Min.Z],[bbox.Max.X,bbox.Max.Y,bbox.Max.Z]]};json.dump(report,open(r+'final-save.json','w'),indent=2);result=report
