import Rhino,clr
result={'methods':[str(x) for x in clr.GetClrType(Rhino.RhinoApp).GetMethods() if 'Exit' in x.Name or 'Quit' in x.Name]}
