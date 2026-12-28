import Rhino,json,os
r='.//artifacts/south-update-20261117/';path=r+'主体更新-会话恢复.3dm';assert not os.path.exists(path);assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-SaveAs "'+path+'" _Enter',False)
other=Rhino.RhinoDoc.FromRuntimeSerialNumber(268435458);cad=r+'CAD参考-会话恢复.3dm';assert other and not os.path.exists(cad);assert Rhino.RhinoApp.RunScript(other.RuntimeSerialNumber,'_-SaveAs "'+cad+'" _Enter',False)
result={'model_recovery':path,'cad_recovery':cad,'model_path':doc.Path,'cad_path':other.Path}
