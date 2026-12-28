import Rhino,json,collections
R='.//artifacts/south-dorm-fix-20261123/';f=Rhino.FileIO.File3dm.Read(R+'base.3dm');rows=[]
for o in f.Objects:
 a=o.Attributes;u=a.GetUserStrings();d={k:u[k]for k in u.AllKeys};g=o.Geometry
 if d.get('BuildingZone')=='Dormitory' or str(d.get('StairCore','')).startswith('DORM-'):
  row={'id':str(a.ObjectId),'layer':f.Layers[a.LayerIndex].FullPath,'users':d,'type':g.GetType().Name}
  if isinstance(g,Rhino.Geometry.Brep):row.update(faces=g.Faces.Count,planar=sum(ff.IsPlanar(.01)for ff in g.Faces),solid=g.IsSolid)
  rows.append(row)
json.dump(rows,open(R+'inventory.json','w'),ensure_ascii=False,indent=2);result={'count':len(rows),'roles':dict(collections.Counter(r['users'].get('AIRole')for r in rows)),'walls':[r for r in rows if r['users'].get('AIRole')=='wall_solid']}
