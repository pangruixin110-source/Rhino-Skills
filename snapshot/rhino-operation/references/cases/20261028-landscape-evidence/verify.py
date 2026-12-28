import Rhino, json
path='/tmp/south-fish-20261028/20261028-首层-景观栏杆与鱼状雕塑-第1次修改.3dm'
f=Rhino.FileIO.File3dm.Read(path)
instances=[]; solids=[]; other=[]
for o in f.Objects:
 g=o.Geometry
 if isinstance(g,Rhino.Geometry.InstanceReferenceGeometry): instances.append(str(o.Attributes.ObjectId))
 elif isinstance(g,Rhino.Geometry.Brep):
  assert g.IsValid and g.IsSolid
  assert len(g.DuplicateNakedEdgeCurves(True,True))==0
  solids.append(g)
 else: other.append(str(g.ObjectType))
expected=json.load(open('/tmp/south-fish-20261028/ids.json'))
assert set(instances)==set(expected)
assert len(solids)==17 and len(other)==0
assert len(list(f.InstanceDefinitions))==15
text=[l for l in f.Layers if l.Name=='text'][0]
assert not text.IsVisible
# Return to perspective, retain both zoomed views in the deliverable.
v=next(v for v in doc.Views if v.ActiveViewport.Name=='Perspective'); doc.Views.ActiveView=v
doc.Objects.UnselectAll(); doc.Views.Redraw()
Rhino.RhinoApp.RunScript('_-ViewCaptureToClipboard _Width=1800 _Height=900 _Enter',False)
result={'readback_instances':len(instances),'closed_valid_definition_breps':len(solids),'blocks':len(list(f.InstanceDefinitions)),'no_loose_curves':True,'text_layer_off':True,'save_verified':True}
