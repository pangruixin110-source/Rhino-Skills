import Rhino,System,json,collections
G=Rhino.Geometry;W='.//artifacts/south-windows-20261125/';f=Rhino.FileIO.File3dm.Read(W+'base.3dm');lu={o.Attributes.ObjectId:o for o in f.Objects};defs={d.Id:d for d in f.AllInstanceDefinitions}
def bbox(g,x=G.Transform.Identity):
 if isinstance(g,G.InstanceReferenceGeometry):
  bb=G.BoundingBox.Empty
  for oid in defs[g.ParentIdefId].GetObjectIds():bb.Union(bbox(lu[oid].Geometry,x*g.Xform))
  return bb
 d=g.Duplicate();d.Transform(x);return d.GetBoundingBox(True)
rows=[]
for o in f.Objects:
 a=o.Attributes
 if a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:continue
 layer=f.Layers[a.LayerIndex].FullPath;role=a.GetUserString('AIRole')
 if layer.startswith('AI建模')and(role in ['wall_solid','window_plane']or'窗'in layer):
  u=a.GetUserStrings();b=bbox(o.Geometry);rows.append({'id':str(a.ObjectId),'role':role,'layer':layer,'type':o.Geometry.GetType().Name,'users':{k:u[k]for k in u.AllKeys},'bbox':[list(b.Min),list(b.Max)]})
json.dump(rows,open(W+'survey.json','w'),ensure_ascii=False,indent=2);result={'serial':doc.RuntimeSerialNumber,'path':doc.Path,'units':str(doc.ModelUnitSystem),'tol':doc.ModelAbsoluteTolerance,'rows':len(rows),'counts':{str(k):v for k,v in collections.Counter((r['users'].get('AIFloor'),r['users'].get('BuildingZone'),r['role'])for r in rows).items()}}
