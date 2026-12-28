from plot import *
from collections import Counter
for o in f.Objects:
 if o.Attributes.IsInstanceDefinitionObject:continue
 g=o.Geometry;l=o.Attributes.LayerIndex
 if isinstance(g,r.InstanceReference):
  x=g.Xform
  print(l,'block',defs[g.ParentIdefId].Name,tuple(round(v,2) for v in [x.M03,x.M13]),Counter(t for t,_ in lines(o)))
 elif l in (14,15,3):
  print(l,type(g).__name__,str(g.GetBoundingBox()), 'closed',getattr(g,'IsClosed',None))
