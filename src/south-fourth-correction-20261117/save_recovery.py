import Rhino,json,os
R='.//artifacts/south-fourth-correction-20261117/'
p=R+'会话恢复-非交付.3dm';assert not os.path.exists(p);o=Rhino.FileIO.FileWriteOptions();o.FileVersion=8;o.UpdateDocumentPath=True;o.IncludeRenderMeshes=False;assert doc.WriteFile(p,o)
result={'path':doc.Path,'modified':doc.Modified,'serial':doc.RuntimeSerialNumber};json.dump(result,open(R+'recovery.json','w'),ensure_ascii=False,indent=2)
