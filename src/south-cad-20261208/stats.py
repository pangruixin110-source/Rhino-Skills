import json,collections
from pathlib import Path
import rhino3dm as r
f=r.File3dm.Read('cad-native.3dm')
frames=json.loads(Path('frames.json').read_text())
def ds(g):
 b=g.GetBoundingBox()
 return ([b.Min.X,b.Min.Y],[b.Max.X,b.Max.Y])
for row in frames:row['counts']=collections.Counter()
for o in f.Objects:
 if o.Attributes.IsInstanceDefinitionObject:continue
 g=o.Geometry;n=f.Layers[o.Attributes.LayerIndex].FullPath
 if not isinstance(g,(r.Curve,r.InstanceReference,r.Hatch)):continue
 (x,y),(u,v)=ds(g)
 row=next((a for a in frames if a['origin'][0]-.01<=x and a['origin'][1]-.01<=y and a['max'][0]+.01>=u and a['max'][1]+.01>=v),None)
 if row:row['counts'][n]+=1
for b in sorted(frames,key=lambda b:(b['role'],b['floor'])):
 print(b['role'],b['floor'],dict(b['counts'].most_common(12)))
