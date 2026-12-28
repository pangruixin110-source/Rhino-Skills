import rhino3dm as r,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
f=r.File3dm.Read('20261203 围墙.3dm')
defs={d.Id:d for d in f.InstanceDefinitions}
objs={o.Attributes.Id:o for o in f.Objects}
def lines(o,xform=None,layer=None):
 g=o.Geometry
 l=o.Attributes.LayerIndex if layer is None else layer
 if isinstance(g,r.InstanceReference):
  t=g.Xform if xform is None else r.Transform.Multiply(xform,g.Xform)
  for i in defs[g.ParentIdefId].GetObjectIds():
   yield from lines(objs[i],t,l)
 elif isinstance(g,r.Curve):
  g=g.Duplicate()
  if xform is not None:g.Transform(xform)
  pts=g.TryGetPolyline()
  if pts is None:
   t=g.Domain
   pts=[g.PointAt(t.T0+(t.T1-t.T0)*i/50) for i in range(51)]
  yield l,[(p.X,p.Y) for p in pts]
groups={}
for o in f.Objects:
 if o.Attributes.IsInstanceDefinitionObject:continue
 for l,xy in lines(o):
  k='A' if xy[0][0]<500000 else ('B' if xy[0][1]>-2190000 else 'C')
  if xy[0][0]>2300000:k='D'
  groups.setdefault(k,[]).append((l,xy))
for k,rows in groups.items():
 fig,ax=plt.subplots(figsize=(15,11))
 for match in [False,True]:
  ax.add_collection(LineCollection([xy for l,xy in rows if (l==15)==match],colors='#d32f2f' if match else '#89929b',linewidths=.65 if match else .27))
 ax.autoscale();ax.set_aspect('equal');ax.grid(alpha=.2)
 fig.savefig(k+'.png',dpi=140)
