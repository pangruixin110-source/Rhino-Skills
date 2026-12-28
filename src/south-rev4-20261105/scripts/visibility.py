import Rhino,System,json
r='.//artifacts/south-rev4-20261105/';rows=[]
for sid in json.load(open(r+'generated-ids.json')):
 o=doc.Objects.FindId(System.Guid(sid));a=o.Attributes
 if a.GetUserString('AIRole')=='wall_solid' and a.GetUserString('BuildingZone')=='Dormitory':
  b=o.Geometry.GetBoundingBox(True);l=doc.Layers[a.LayerIndex];rows.append({'id':sid,'f':a.GetUserString('AIFloor'),'hidden':o.IsHidden,'visible':o.Visible,'layer':l.FullPath,'layerVisible':l.IsVisible,'bbox':[[b.Min.X,b.Min.Y,b.Min.Z],[b.Max.X,b.Max.Y,b.Max.Z]],'volume':Rhino.Geometry.VolumeMassProperties.Compute(o.Geometry).Volume})
result=rows;json.dump(rows,open(r+'wall-vis.json','w'))
