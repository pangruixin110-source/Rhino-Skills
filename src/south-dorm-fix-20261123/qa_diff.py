import Rhino,json
W='.//artifacts/south-dorm-fix-20261123/';J=json.load(open(W+'build-report.json'));a=Rhino.FileIO.File3dm.Read(W+'base.3dm');b=Rhino.FileIO.File3dm.Read(J['full']);lu={str(o.Attributes.ObjectId):o for o in b.Objects};changed={r['id']for r in J['changed_attributes']};props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity'];diff=[]
for o in a.Objects:
 sid=str(o.Attributes.ObjectId)
 if sid in changed:continue
 n=lu[sid];d={k:[str(getattr(o.Attributes,k)),str(getattr(n.Attributes,k))]for k in props if getattr(o.Attributes,k)!=getattr(n.Attributes,k)}
 u=o.Attributes.GetUserStrings();v=n.Attributes.GetUserStrings()
 if {k:u[k]for k in u.AllKeys}!={k:v[k]for k in v.AllKeys}:d['users']=[{k:u[k]for k in u.AllKeys},{k:v[k]for k in v.AllKeys}]
 if list(o.Attributes.GetGroupList()or[])!=list(n.Attributes.GetGroupList()or[]):d['groups']=[list(o.Attributes.GetGroupList()or[]),list(n.Attributes.GetGroupList()or[])]
 if d:diff.append({'id':sid,'layer':a.Layers[o.Attributes.LayerIndex].FullPath,'role':o.Attributes.GetUserString('AIRole'),'diff':d})
json.dump(diff,open(W+'qa-attribute-diff.json','w'),ensure_ascii=False,indent=2);result={'diff_count':len(diff),'first':diff[:4],'modified':doc.Modified}
