import Rhino,json
path='/Desktop/inputs/20261104/155-20261023-南方某小学-平面图(无景观）_t3_t3_t3/20261023-南方某小学-平面图(无景观）_t3_t3_t3.dwg'
assert doc.Objects.Count==0
ok=Rhino.RhinoApp.RunScript('_-Import "'+path+'" _Enter',False)
result={'ok':ok,'objects':doc.Objects.Count,'units':str(doc.ModelUnitSystem)}
