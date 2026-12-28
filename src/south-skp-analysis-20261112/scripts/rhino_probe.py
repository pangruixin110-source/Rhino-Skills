import Rhino,importlib.util
result={'numpy':bool(importlib.util.find_spec('numpy')),'views':[v.ActiveViewport.Name for v in doc.Views],'serial':doc.RuntimeSerialNumber,'objects':doc.Objects.Count}
