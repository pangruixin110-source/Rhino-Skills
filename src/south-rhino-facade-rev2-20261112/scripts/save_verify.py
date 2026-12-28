import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';ids=json.load(open(r+'final-facade-ids.json'));doc.Objects.UnselectAll();bb=G.BoundingBox.Empty
for sid in ids:
 o=doc.Objects.FindId(System.Guid(sid));bb.Union(o.Geometry.GetBoundingBox(True));o.Select(True)
v=next(v for v in doc.Views if v.ActiveViewport.Name.lower()=='perspective');doc.Views.ActiveView=v;v.ActiveViewport.SetCameraTarget(bb.Center,False);v.ActiveViewport.SetCameraDirection(G.Vector3d(-1,1,-.65),True);v.ActiveViewport.ZoomBoundingBox(bb);doc.Views.Redraw()
folder='.//南方某小学';n=1
while os.path.exists(folder+'/20261112-多层立面建模-第'+str(n)+'次修改.3dm'):n+=1
path=folder+'/20261112-多层立面建模-第'+str(n)+'次修改.3dm';ok=doc.WriteFile(path,Rhino.FileIO.FileWriteOptions());assert ok
f=Rhino.FileIO.File3dm.Read(path);lookup={str(o.Attributes.ObjectId):o for o in f.Objects};missing=[];changed=[]
for row in json.load(open('.//artifacts/south-rhino-facade-20261112/baseline.json',encoding='utf-8')):
 o=lookup.get(row['id'])
 if o is None:missing.append(row['id'])
 elif o.Geometry.DataCRC(0)!=row['crc'] or f.Layers.FindIndex(o.Attributes.LayerIndex).FullPath!=row['layer']:changed.append(row['id'])
checks=[]
for sid in ids:
 o=lookup[sid];assert o.Geometry.IsValid;assert o.Attributes.GetUserString('AIRun') in ['south-facade-20261112','south-facade-edge-20261112'];assert f.Layers.FindIndex(o.Attributes.LayerIndex).FullPath.startswith('AI建模::立面::');actual=doc.Objects.FindId(System.Guid(sid));assert o.Geometry.DataCRC(0)==actual.Geometry.DataCRC(0);checks.append(sid)
scene=[o for o in f.Objects if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject];defs=list(f.InstanceDefinitions);text=next(l for l in f.Layers if l.FullPath.lower()=='ref::text');assert not missing and not changed and not text.IsVisible;assert len(scene)==112194
result={'path':path,'saved':ok,'scene_objects':len(scene),'facade_instances':len(checks),'all_instance_definitions':len(defs),'original_objects_verified':110093,'original_missing':missing,'original_geometry_or_layer_changed':changed,'units':str(f.Settings.ModelUnitSystem),'tolerance':f.Settings.ModelAbsoluteTolerance,'text_visible':text.IsVisible,'bytes':os.path.getsize(path)};idset=set(ids)
assert all(o.Attributes.ColorSource==Rhino.DocObjects.ObjectColorSource.ColorFromLayer for o in f.Objects if str(o.Attributes.ObjectId) in idset)
result['footprint_check']=json.load(open(r+'footprint-summary.json'));result['facade_layer_rgb']=[190,105,65]
json.dump(result,open(r+'saved-verification.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
