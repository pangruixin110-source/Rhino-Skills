import Rhino,json,collections
W='.//artifacts/south-dorm-fix-20261123/';J=json.load(open(W+'build-report.json'));a=Rhino.FileIO.File3dm.Read(W+'base.3dm');b=Rhino.FileIO.File3dm.Read(J['full']);lu={str(o.Attributes.ObjectId):o for o in b.Objects};walls=set(J['walls']);diff=[]
for o in a.Objects:
 sid=str(o.Attributes.ObjectId);n=lu[sid]
 if sid not in walls and o.Geometry.DataCRC(0)!=n.Geometry.DataCRC(0):diff.append({'id':sid,'type':o.Geometry.GetType().Name,'role':o.Attributes.GetUserString('AIRole'),'layer':a.Layers[o.Attributes.LayerIndex].FullPath})
json.dump(diff,open(W+'native-save-geometry-diff.json','w'),ensure_ascii=False,indent=2);result={'geometry_rewritten_types':dict(collections.Counter(r['type']for r in diff)),'first':diff[:4],'views_api':[s for s in dir(a.Views)if not s.startswith('_')],'viewcount':len(list(b.Views))}
