import Rhino,System,json
r='.//artifacts/south-update-20261117/';assert doc.Path.endswith('主体更新-会话恢复.3dm')
other=Rhino.RhinoDoc.FromRuntimeSerialNumber(268435458);assert other.Path.endswith('CAD参考-会话恢复.3dm')
# Normal Rhino application exit, scheduled after the adapter can return its receipt.
started=System.DateTime.UtcNow
def exit_after_receipt(sender,args):
 if (System.DateTime.UtcNow-started).TotalSeconds<3:return
 Rhino.RhinoApp.Idle-=exit_after_receipt
 Rhino.RhinoApp.Exit()
Rhino.RhinoApp.Idle+=exit_after_receipt
result={'normal_exit_scheduled':True,'model_recovery':doc.Path,'cad_recovery':other.Path}
