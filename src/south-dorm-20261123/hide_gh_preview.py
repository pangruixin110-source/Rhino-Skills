import Rhino,clr,json
clr.AddReference('Grasshopper');import Grasshopper as GH
R='.//artifacts/south-dorm-20261123/';H=json.load(open(R+'handrail-report.json'));rows=[]
for gd in GH.Instances.DocumentServer:
 p=next((o for o in gd.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9'),None);n=len(list(p.PersistentData.AllData(True)))if p is not None else 0
 if p is not None and n==len(H['records']):gd.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
 rows.append({'id':str(gd.DocumentID),'path':gd.FilePath,'curves':n,'preview':str(gd.PreviewMode)})
if GH.Instances.ActiveCanvas and GH.Instances.ActiveCanvas.Document:
 gd=GH.Instances.ActiveCanvas.Document;p=next((o for o in gd.Objects if str(o.InstanceGuid)=='65832878-3cfc-42f9-9456-ff143951a9d9'),None)
 if p is not None and len(list(p.PersistentData.AllData(True)))==len(H['records']):gd.PreviewMode=GH.Kernel.GH_PreviewMode.Disabled
GH.Instances.RedrawAll();doc.Views.Redraw();result=rows
