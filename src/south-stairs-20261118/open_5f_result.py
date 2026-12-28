import Rhino,json
R='.//artifacts/south-stairs-20261118/';p=json.load(open(R+'5f-build-report.json'))['path'];d=Rhino.RhinoDoc.Open(p);assert d;result={'serial':d.RuntimeSerialNumber,'path':d.Path,'objects':d.Objects.Count};json.dump(result,open(R+'5f-result-session.json','w'),ensure_ascii=False)
