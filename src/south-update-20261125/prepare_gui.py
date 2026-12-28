import Rhino,json,os,clr
R='.//artifacts/south-update-20261125/';assert json.load(open(R+'qa-report.json'))['passed'];path=R+'会话建模检查点-打开成果前.3dm';opts=Rhino.FileIO.FileWriteOptions();opts.FileVersion=9;opts.SuppressDialogBoxes=True;opts.UpdateDocumentPath=True;assert doc.WriteFile(path,opts);doc.Modified=False
clr.AddReference('Grasshopper');import Grasshopper as GH
for gd in GH.Instances.DocumentServer:
 if (gd.FilePath or'').startswith(R):
  for o in gd.Objects:
   if hasattr(o,'Hidden'):o.Hidden=True
  save=GH.Kernel.GH_DocumentIO();save.Document=gd;assert save.SaveQuiet(gd.FilePath);gd.Modified=False
GH.Instances.DocumentEditor.Hide();result={'saved_base_checkpoint':path,'modified':doc.Modified,'target':json.load(open(R+'final-report.json'))['path']}
