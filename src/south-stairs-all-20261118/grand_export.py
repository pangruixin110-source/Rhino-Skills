import Rhino,System,json
R='.//artifacts/south-stairs-all-20261118/';O='.//artifacts/south-stairs-20261118/';cs=json.load(open(O+'stair-clusters-draft.json'));c=next(c for c in cs if c['floor']=='GF'and c['cluster']==0);f=Rhino.FileIO.File3dm.Read(O+'cad-native.3dm');lookup={str(o.Attributes.ObjectId):o for o in f.Objects};rows=[]
for i in [44,45,46,47,48,49,50,51,52]:
 o=lookup[c['source_ids'][i]];g=o.Geometry;ok,p=g.TryGetPolyline()
 if ok:pts=[[v.X-2776498.2086981605,v.Y+1928678.0045215609]for v in p]
 else:pts=c['points'][i]
 rows.append({'index':i,'points':pts})
json.dump(rows,open(R+'grand-contours.json','w'),ensure_ascii=False,indent=2);result=rows
