import Rhino,json,os
R='.//artifacts/south-stairs-rebuild-20261118/'
rows=[]
for d in Rhino.RhinoDoc.OpenDocuments():
 if not len(list(d.Objects)) and not d.Modified:continue
 path=R+'会话恢复-'+str(d.RuntimeSerialNumber)+'.3dm'
 assert not os.path.exists(path),path
 opt=Rhino.FileIO.FileWriteOptions();opt.UpdateDocumentPath=True;opt.SuppressDialogBoxes=True
 ok=d.WriteFile(path,opt)
 assert ok and os.path.exists(path),(d.RuntimeSerialNumber,path)
 rows.append({'serial':d.RuntimeSerialNumber,'path':path,'saved':ok,'modified':d.Modified})
json.dump(rows,open(R+'saved-sessions.json','w'),ensure_ascii=False,indent=2)
