from plot import *
from collections import Counter
import numpy as np
from shapely.geometry import Polygon
from itertools import groupby
for o in f.Objects:
 if o.Attributes.IsInstanceDefinitionObject or o.Attributes.LayerIndex!=15:continue
 g=o.Geometry
 if isinstance(g,r.InstanceReference):continue
 pts=[(p.X,p.Y) for p in g.TryGetPolyline()]; poly=Polygon(pts) if len(pts)>3 and pts[0]==pts[-1] else None
 if poly:
  a=np.array(pts); vals=np.linalg.norm(np.diff(a,axis=0),axis=1); w,h=np.ptp(a,axis=0)
  if w>310 and h>310 or max(w,h)<3000 or abs(w-248)<5 or abs(h-300)<5 and w>8000:
   print(len(a),int(poly.area),[round(v,1) for v in vals],(round(poly.centroid.x,1),round(poly.centroid.y,1)))
print('lev')
for l,p in groups['B']:
 if l==26:print([tuple(round(v,1) for v in q) for q in p])
