VIEW='perspective';FOCUS='grand-context';SELECT=False
import Rhino,System,json
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';J=json.load(open(R+'final-report.json'));B=json.load(open(R+'building-report.json'));sl=json.load(open(R+'slab-report.json'));ids=set(B['walls'])|{p['id']for p in B['panels']}|{a['id']for a in J['added']if a['role']!='stair_handrail_path'}|{sid for r in sl['changes']for sid in r['new_ids']};grand={a['id']for a in J['added']if a['role']!='stair_handrail_path'};S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True;objects=[o for o in doc.Objects.GetObjectList(S)if not o.IsInstanceDefinitionGeometry];hidden=[];locked=[];bb=G.BoundingBox.Empty;selected=[];doc.Objects.UnselectAll()
try:
 for o in objects:
  sid=str(o.Id);keep=sid in ids
  if FOCUS in['grand','grand-context']:keep=sid in grand
  if FOCUS=='3F-walls':keep=sid in(set(B['walls'])|{p['id']for p in B['panels']})and o.Attributes.GetUserString('AIFloor')=='3F'
  if FOCUS=='full':keep=not o.IsHidden
  if keep and not o.IsHidden:
   if o.IsLocked:doc.Objects.Unlock(o.Id,True);locked.append(o.Id)
   o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True));selected.append(sid)
  elif FOCUS not in['full','grand-context']and not o.IsHidden:
   if o.IsLocked:locked.append(o.Id)
   if doc.Objects.Hide(o.Id,True):hidden.append(o.Id)
 v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()==VIEW);doc.Views.ActiveView=v;v.ActiveViewport.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
 if VIEW=='perspective':v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.7),True)
 assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
 if not SELECT:doc.Objects.UnselectAll()
 doc.Views.Redraw();assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1800 _Height=1250 _Enter',False)
finally:
 for sid in hidden:doc.Objects.Show(sid,True)
 for sid in locked:doc.Objects.Lock(sid,True)
 doc.Objects.UnselectAll();doc.Views.Redraw()
result={'serial':doc.RuntimeSerialNumber,'view':VIEW,'focus':FOCUS,'selected_for_zoom':len(selected),'restored_hidden':len(hidden),'capture':True}
