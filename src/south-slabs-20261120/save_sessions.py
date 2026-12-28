import Rhino,System,json,os
R='.//artifacts/south-slabs-20261120/'
saved=[]
for d in Rhino.RhinoDoc.OpenDocuments():
 if not d.Modified:continue
 p=R+'会话恢复-'+str(d.RuntimeSerialNumber)+'.3dm';assert not os.path.exists(p)
 opt=Rhino.FileIO.FileWriteOptions();opt.FileVersion=8;opt.SuppressDialogBoxes=True;opt.UpdateDocumentPath=True
 assert d.WriteFile(p,opt);d.Modified=False;saved.append({'serial':d.RuntimeSerialNumber,'path':p})
ghs=[]
result={'saved_rhino_sessions':saved,'saved_gh_sessions':ghs}
json.dump(result,open(R+'session-save-report.json','w'),ensure_ascii=False,indent=2)
