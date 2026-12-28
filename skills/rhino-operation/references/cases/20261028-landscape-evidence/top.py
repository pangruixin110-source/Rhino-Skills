import Rhino, System, json
G=Rhino.Geometry
ids=json.load(open('/tmp/south-fish-20261028/ids.json'))
doc.Objects.UnselectAll()
for oid in ids: doc.Objects.FindId(System.Guid(oid)).Select(True)
v=next(v for v in doc.Views if v.ActiveViewport.Name=='Top')
doc.Views.ActiveView=v
vp=v.ActiveViewport

vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
vp.ConstructionGridVisible=False; vp.ConstructionAxesVisible=False; vp.WorldAxesIconVisible=False
Rhino.RhinoApp.RunScript('_Zoom _Selected',False)
doc.Views.Redraw()
ok=Rhino.RhinoApp.RunScript('_-ViewCaptureToClipboard _Width=1800 _Height=900 _Enter',False)
result={'capture':ok,'selected':len(list(doc.Objects.GetSelectedObjects(False,False))),'view':vp.Name}
