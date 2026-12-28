import Rhino,json
p='.//artifacts/south-stairs-all-20261118/工作副本-接续5F.3dm'
d=Rhino.RhinoDoc.Open(p);result=[{'serial':x.RuntimeSerialNumber,'path':x.Path}for x in Rhino.RhinoDoc.OpenDocuments()]
