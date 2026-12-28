import Rhino,json,os
R='.//artifacts/south-stairs-20261118/';rows=[]
for d in Rhino.RhinoDoc.OpenDocuments():
 if d.Objects.Count==0 and not d.Modified:continue
 p=R+'会话恢复-'+str(d.RuntimeSerialNumber)+'.3dm'
 if os.path.exists(p):raise Exception('Recovery exists')
 opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=8;opts.UpdateDocumentPath=True;assert d.WriteFile(p,opts);rows.append({'serial':d.RuntimeSerialNumber,'path':d.Path,'modified':d.Modified})
json.dump(rows,open(R+'session-recoveries5.json','w'),ensure_ascii=False,indent=2);result=rows
