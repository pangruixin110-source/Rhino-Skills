import Rhino,json
R='.//artifacts/south-stairs-all-20261118/';p=json.load(open(R+'build-report.json'))['path'];Rhino.RhinoDoc.Open(p);d=next(d for d in Rhino.RhinoDoc.OpenDocuments()if d.Path==p);result={'serial':d.RuntimeSerialNumber,'path':d.Path,'objects':d.Objects.Count};json.dump(result,open(R+'result-session.json','w'),ensure_ascii=False)
