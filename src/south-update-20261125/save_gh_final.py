import Rhino,System,clr,json
clr.AddReference('Grasshopper');import Grasshopper as GH
R='.//artifacts/south-update-20261125/';B=json.load(open(R+'gh-bake-report.json'));path=B['gh_path'];io=GH.Kernel.GH_DocumentIO();assert io.Open(path);gd=io.Document;gd.Enabled=True;gd.NewSolution(False);pipe=next(o for o in gd.Objects if o.Name=='Mesh Pipe');meshes=[x.Value for x in pipe.Params.Output[0].VolatileData.AllData(True)];assert len(meshes)==3 and sum(m.Vertices.Count//80 for m in meshes)==740;assert len(list(gd.Objects))==17
assert io.SaveQuiet(path);gd.Modified=False;closed=[]
for serverdoc in list(GH.Instances.DocumentServer):
 param=next((o for o in serverdoc.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9'),None)
 if param is not None and param.PersistentData.DataCount==3 and len(list(serverdoc.Objects))==17:
  saver=GH.Kernel.GH_DocumentIO();saver.Document=serverdoc;assert saver.SaveQuiet(path);serverdoc.Modified=False;GH.Instances.DocumentServer.RemoveDocument(serverdoc);closed.append(serverdoc.FilePath)
result={'gh_saved':path,'reopen_components':17,'reopen_meshes':3,'reopen_posts':740,'task_canvas_closed':closed};json.dump(result,open(R+'gh-final-save.json','w'),ensure_ascii=False,indent=2)
