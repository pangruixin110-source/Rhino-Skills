import Rhino,json
R='.//artifacts/south-stairs-20261118/';p=json.load(open(R+'5f-build-report.json'))['path'];d=next(x for x in Rhino.RhinoDoc.OpenDocuments() if x.Path==p);result={'serial':d.RuntimeSerialNumber,'path':d.Path,'objects':d.Objects.Count};json.dump(result,open(R+'5f-result-session.json','w'),ensure_ascii=False)
