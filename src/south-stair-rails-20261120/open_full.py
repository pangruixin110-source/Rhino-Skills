import Rhino,clr,json
clr.AddReference('Grasshopper');import Grasshopper as GH
R='.//artifacts/south-stair-rails-20261120/';J=json.load(open(R+'build-report.json'))
for gd in GH.Instances.DocumentServer:
 if gd.FilePath==J['gh']:gd.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
Rhino.RhinoDoc.Open(J['full']);d=next(d for d in Rhino.RhinoDoc.OpenDocuments()if d.Path==J['full']);docids=[str(o.Id)for o in d.Objects];r={'serial':d.RuntimeSerialNumber,'path':d.Path,'objects':len(docids),'views':[v.ActiveViewport.Name for v in d.Views]};json.dump(r,open(R+'result-session.json','w'),ensure_ascii=False,indent=2);result=r
