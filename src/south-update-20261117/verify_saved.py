import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-update-20261117/';journal=json.load(open(r+'merge-journal.json'));ids=journal['created_ids'];doc.Objects.UnselectAll();bb=G.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));assert o and not o.IsDeleted;o.Select(True);bb.Union(o.Geometry.GetBoundingBox(True))
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.65),True);Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_Zoom _Selected',False);v.ActiveViewport.ZoomBoundingBox(bb)
path=r+'20261117-门窗墙体楼板更新-第1次修改.3dm';assert os.path.exists(path)
f=Rhino.FileIO.File3dm.Read(path);lookup={str(o.Attributes.ObjectId):o for o in f.Objects};removed=set(journal['removed_ids']);base=json.load(open(r+'baseline-objects.json'));changed=[];missing=[];dimension=[]
for row in base:
 if row['id'] in removed:continue
 o=lookup.get(row['id'])
 if o is None:missing.append(row['id'])
 elif o.Geometry.DataCRC(0)!=row['crc'] or f.Layers.FindIndex(o.Attributes.LayerIndex).FullPath!=row['layer']:changed.append(row['id'])
assert not missing and not changed,(missing[:5],changed[:5]);assert not (removed&set(lookup))
counts={};solids=0
for sid in ids:
 o=lookup[sid];g=o.Geometry;a=o.Attributes;assert g.IsValid;role=a.GetUserString('AIRole');counts[role]=counts.get(role,0)+1
 if role in ['wall_solid','slab_finish_200','slab_structure_100','sliding_door_leaf']:
  assert g.IsSolid and not len(g.DuplicateNakedEdgeCurves(True,True) or []);solids+=1
 actual=doc.Objects.FindId(System.Guid(sid));assert g.DataCRC(0)==actual.Geometry.DataCRC(0)
 b=actual.Geometry.GetBoundingBox(True);z=float(a.GetUserString('FloorBase'));h=float(a.GetUserString('FloorHeight'))
 if role in ['door_plane','sliding_door_leaf']:assert abs(b.Min.Z-z)<.01 and abs(b.Max.Z-z-2200)<.01
 if role=='window_plane':assert abs(b.Min.Z-z-900)<.01 and abs(b.Max.Z-z-h+950)<.01
# Verify original layer attributes and original definitions unchanged.
layerchanges=[]
original=Rhino.FileIO.File3dm.Read(json.load(open(r+'baseline.json'))['source'])
def layer_signature(l):
 return {'name':l.Name,'parent':str(l.ParentLayerId),'color':l.Color.ToArgb(),'plotcolor':l.PlotColor.ToArgb(),'plotweight':l.PlotWeight,'linetype':l.LinetypeIndex,'visible':l.IsVisible,'locked':l.IsLocked,'material':l.RenderMaterialIndex,'expanded':l.IsExpanded}
current_layers={str(l.Id):l for l in f.Layers}
for layer in original.Layers:
 current=current_layers.get(str(layer.Id))
 if current is None or layer_signature(current)!=layer_signature(layer):layerchanges.append(layer.FullPath)
assert not layerchanges,layerchanges
text=next(l for l in f.Layers if l.FullPath.lower()=='ref::text');assert not text.IsVisible
scene=[o for o in f.Objects if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject]
assert len(scene)==len(base)-len(removed)+len(ids)
report={'path':path,'saved':True,'version':8,'scene_objects':len(scene),'created':len(ids),'removed':len(removed),'preserved':len(base)-len(removed),'unchanged_geometry_and_layers':True,'counts':counts,'valid_closed_solids':solids,'original_layer_changes':layerchanges,'text_visible':text.IsVisible,'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance,'bytes':os.path.getsize(path),'used_grasshopper':False,'recovery':r+'主体更新-会话恢复.3dm'}
json.dump(report,open(r+'saved-model.json','w'),ensure_ascii=False,indent=2);result=report
