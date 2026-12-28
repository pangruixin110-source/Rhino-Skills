import Rhino
assert doc.Objects.Count==0
path='/Desktop/inputs/20261105/156-20261023-南方某小学-平面图(无景观）_t3_t3_t3/20261023-南方某小学-平面图(无景观）_t3_t3_t3.dwg'
ok=Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_-Import "'+path+'" _Enter',False)
result={'ok':ok,'objects':doc.Objects.Count,'serial':doc.RuntimeSerialNumber,'units':str(doc.ModelUnitSystem)}
