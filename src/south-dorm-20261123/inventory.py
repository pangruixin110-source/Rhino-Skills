import Rhino,json,collections
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';f=Rhino.FileIO.File3dm.Read(R+'base.3dm');objs={o.Attributes.ObjectId:o for o in f.Objects};defs={d.Id:d for d in f.AllInstanceDefinitions}
def bb(g,xf=G.Transform.Identity):
 if isinstance(g,G.InstanceReferenceGeometry):
  result=G.BoundingBox.Empty
  for oid in defs[g.ParentIdefId].GetObjectIds():result.Union(bb(objs[oid].Geometry,xf*g.Xform))
  return result
 q=g.Duplicate();q.Transform(xf);return q.GetBoundingBox(True)
rows=[]
for o in f.Objects:
 a=o.Attributes
 if a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:continue
 b=bb(o.Geometry);u=a.GetUserStrings();rows.append({'id':str(a.ObjectId),'layer':f.Layers[a.LayerIndex].FullPath,'type':o.Geometry.GetType().Name,'bbox':[list(b.Min),list(b.Max)],'users':{k:u[k]for k in u.AllKeys},'name':a.Name})
json.dump(rows,open(R+'inventory.json','w'),ensure_ascii=False,indent=2);selected=[r for r in rows if r['layer'].startswith('AI建模')and r['bbox'][1][0]>80547 and r['bbox'][0][0]<100850 and r['bbox'][1][1]>87800 and r['bbox'][0][1]<103600 and r['bbox'][1][2]>8600];result={'scene':len(rows),'in_dorm_envelope':len(selected),'roles':dict(collections.Counter(r['users'].get('AIRole')for r in selected))}
