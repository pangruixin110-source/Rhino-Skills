VIEW='perspective';SELECT=False
import Rhino,System,json
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';ids=set(sid for sid in json.load(open(R+'5f-build-report.json'))['created_ids'] if doc.Objects.FindId(System.Guid(sid)).Attributes.GetUserString('StairCore')in ['N01','N02']);S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True;hidden=[];bb=G.BoundingBox.Empty;doc.Objects.UnselectAll()
try:
 for o in doc.Objects.GetObjectList(S):
  if o.IsInstanceDefinitionGeometry:continue
  if str(o.Id)in ids:o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
  elif not o.IsHidden:
   if doc.Objects.Hide(o.Id,True):hidden.append(o.Id)
 v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
 if VIEW=='perspective':v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.8),True)
 zoom=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
 if not SELECT:doc.Objects.UnselectAll()
 doc.Views.Redraw();ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1800 _Height=1250 _Enter',False);assert ok
finally:
 for sid in hidden:doc.Objects.Show(sid,True)
 doc.Objects.UnselectAll();doc.Views.Redraw()
result={'capture':True,'view':VIEW,'selected_for_zoom':len(ids),'restored_hidden':len(hidden)}
