import Rhino,System,json,subprocess
from pathlib import Path
R=Path('.//artifacts/south-sports-dorm-20261202')
G=Rhino.Geometry
D=doc
assert Path(D.Path)==R/'combined-candidate.3dm'
D.Objects.UnselectAll()
S=Rhino.DocObjects.ObjectEnumeratorSettings()
S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True
objects=[o for o in D.Objects.GetObjectList(S) if not o.IsInstanceDefinitionGeometry]
d=json.loads((R/'dorm-report.json').read_text())['new']
s=json.loads((R/'sports-report.json').read_text())['new']
shared_prefix='3F-3F-楼板'
def subject(item):
 if item['role'] in ('sports_finish_region','sports_slab_region'):return True
 if item['role'] in ('slab_remainder','sports_finish_remainder'):return False
 obj=D.Objects.FindId(System.Guid(item['id']))
 return obj and obj.Attributes.GetUserString('BuildingZone')!='CAD-continuous-region'
rows=[o for o in d+s if subject(o)]
allids={System.Guid(o['id']) for o in rows}
initial=[o.Id for o in objects if not o.IsHidden and not o.IsLocked]
views=list(D.Views)
def snap(view_name,filename,items,highlight=True):
 ids={System.Guid(o['id']) for o in items}
 v=next((x for x in views if x.ActiveViewport.Name==view_name),D.Views.ActiveView)
 D.Views.ActiveView=v
 vp=v.ActiveViewport
 vp.SetProjection(getattr(Rhino.Display.DefinedViewportProjection,view_name),view_name,False)
 vp.DisplayMode=Rhino.Display.DisplayModeDescription.FindByName('Shaded')
 D.Objects.UnselectAll()
 hidden=[]
 try:
  for sid in initial:
   if sid not in ids and D.Objects.Hide(sid,True):hidden.append(sid)
  bb=G.BoundingBox.Empty
  for sid in ids:
   obj=D.Objects.FindId(sid)
   assert obj and not obj.IsHidden and not obj.IsLocked,(str(sid),obj.Attributes.LayerIndex if obj else None)
   obj.Select(True)
   bb.Union(obj.Geometry.GetBoundingBox(True))
  picked=len(list(D.Objects.GetSelectedObjects(False,False)))
  assert picked==len(ids),(picked,len(ids))
  if view_name=='Perspective':
   direction=G.Vector3d(.65,-1,1.1);direction.Unitize()
   vp.SetCameraLocations(bb.Center,bb.Center+direction*bb.Diagonal.Length*2)
  assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_Zoom _Selected _Enter',False)
  if not highlight:D.Objects.UnselectAll()
  D.Views.Redraw()
  assert Rhino.RhinoApp.RunScript(D.RuntimeSerialNumber,'_-ViewCaptureToClipboard _Width=1600 _Height=1100 _Enter',False)
  target=R/filename
  subprocess.run(["/usr/bin/swift",str(Path.home()/'.codex/skills/rhino-operation/scripts/clipboard_png.swift'),str(target)],check=True,timeout=35,capture_output=True)
  return {'name':filename,'selection':picked,'view':view_name,'highlight':highlight}
 finally:
  for sid in hidden:assert D.Objects.Show(sid,True)
  D.Objects.UnselectAll()
  D.Views.Redraw()
overview=[]
overview.append(snap('Top','GF-篮球场.png',[o for o in rows if o['floor']=='GF'],False))
overview.append(snap('Top','3F-宿舍家具.png',[o for o in rows if o['floor']=='3F' and o['role'] in ('furniture','wall_solid','window_simple','door_solid','balcony_rail','stair_solid')],False))
overview.append(snap('Top','Top-选中新建对象.png',rows))
overview.append(snap('Perspective','Perspective-选中新建对象.png',rows))
selected=[]
for sid in allids:
 obj=D.Objects.FindId(sid)
 if obj and not obj.IsHidden and not obj.IsLocked:
  obj.Select(True);selected.append(sid)
assert len(list(D.Objects.GetSelectedObjects(False,False)))==len(allids)
(R/'capture-report.json').write_text(json.dumps(overview,ensure_ascii=False,indent=2))
result=overview
