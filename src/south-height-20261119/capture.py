doc=__rhino_doc__
import Rhino,System,json
G=Rhino.Geometry;R='.//artifacts/south-height-20261119/';J=json.load(open(R+'build-report.json'));ids=set([r['id']for r in J['changes']]+J['wall_new']);S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True;objects=[o for o in doc.Objects.GetObjectList(S)if not o.IsInstanceDefinitionGeometry];hidden=[];locked=[];bb=G.BoundingBox.Empty;selected=[];doc.Objects.UnselectAll()
try:
 for o in objects:
  keep=str(o.Id)in ids
  if FOCUS=='upper':keep=o.Attributes.GetUserString('AIFloor')in ['3F','4F','5F','6F','RF']and doc.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::')
  if FOCUS=='local':keep=keep and o.Attributes.GetUserString('AIFloor')=='1F'and(o.Attributes.GetUserString('LocalStair')=='True'or bool(o.Attributes.GetUserString('LocalDrop')))
  if FOCUS=='grand':keep=keep and o.Attributes.GetUserString('StairCore')=='GF-EXTERIOR-GRAND'
  if FOCUS=='full':keep=not o.IsHidden
  if keep:o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True));selected.append(str(o.Id))
  elif FOCUS!='full'and not o.IsHidden:
   if o.IsLocked:locked.append(o.Id)
   if doc.Objects.Hide(o.Id,True):hidden.append(o.Id)
 v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
 if VIEW=='perspective':v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.7),True)
 Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
 if not SELECT:doc.Objects.UnselectAll()
 doc.Views.Redraw();assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1800 _Height=1250 _Enter',False)
finally:
 for sid in hidden:doc.Objects.Show(sid,True)
 for sid in locked:doc.Objects.Lock(sid,True)
 doc.Objects.UnselectAll();doc.Views.Redraw()
result={'view':VIEW,'focus':FOCUS,'selected_for_zoom':len(selected),'restored_hidden':len(hidden),'capture':True}
