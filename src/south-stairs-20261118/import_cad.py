import Rhino,json
R='.//artifacts/south-stairs-20261118/'
d=Rhino.RhinoDoc.CreateHeadless(None);assert d.Import(R+'STAIR.dwg');opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=8;assert d.WriteFile(R+'cad-native.3dm',opts)
result={'serial':d.RuntimeSerialNumber,'objects':d.Objects.Count,'layers':[{'index':l.Index,'path':l.FullPath} for l in d.Layers if not l.IsDeleted]};json.dump(result,open(R+'cad-info.json','w'),ensure_ascii=False,indent=2)
