import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';ids=json.load(open(r+'generated-ids.json'))
for sid in ids:doc.Objects.Show(System.Guid(sid),True)
for sid in json.load(open(r+'capture-hidden.json')):
 o=doc.Objects.FindId(System.Guid(sid))
 if o:doc.Objects.Show(o.Id,True)
tl=next(l for l in doc.Layers if l.FullPath.lower()=='ref::text');tl.IsVisible=False;tl.SetPersistentVisibility(False);doc.Layers.Modify(tl,tl.Index,True)
merge=json.load(open(r+'merge-report.json'));exclude=set(merge['removed_ids']+merge.get('modified_display_ids',[]));bad=[]
for row in json.load(open(r+'merge-baseline.json')):
 if row['id'] in exclude:continue
 o=doc.Objects.FindId(System.Guid(row['id']))
 if o is None or o.Geometry.DataCRC(0)!=row['crc'] or o.Attributes.LayerIndex!=row['layer'] or o.IsHidden!=row['hidden']:bad.append(row['id'])
if bad:raise Exception('Unintended baseline change after captures')
doc.Objects.UnselectAll();box=G.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));o.Select(True);box.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(box.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(box)
assert doc.Path.endswith('20261105-多层建模-第3次修改.3dm')
ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Save',False);result={'save':ok,'path':doc.Path,'model_objects':len(ids),'selected':len(list(doc.Objects.GetSelectedObjects(False,False))),'text_visible':doc.Layers[tl.Index].IsVisible,'modified':doc.Modified};json.dump(result,open(r+'final-save.json','w'),ensure_ascii=False,indent=2)
