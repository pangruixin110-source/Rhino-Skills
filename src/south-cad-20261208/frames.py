import rhino3dm as r,json,re,collections
from pathlib import Path
f=r.File3dm.Read('cad-native.3dm')
labels=[]
frames=[]
for o in f.Objects:
 if o.Attributes.IsInstanceDefinitionObject:continue
 l=f.Layers[o.Attributes.LayerIndex].FullPath
 g=o.Geometry
 if isinstance(g,r.Text) and l=='0':
  p=g.Plane.Origin;labels.append((p.X,p.Y,g.PlainText))
 if l=='建-图框' and isinstance(g,r.Curve):
  b=g.GetBoundingBox();frames.append(dict(id=str(o.Attributes.Id), origin=[b.Min.X,b.Min.Y],max=[b.Max.X,b.Max.Y]))
floor=lambda y:min(range(9),key=lambda i:abs(y-[-1769150,-1928678,-2088206,-2258507,-2428911,-2612195,-2803676,-2995158,-3186639][i]))
for b in frames:
 x,y=b['origin']; u,v=b['max']
 b['floor']=['B1','GF','1F','2F','3F','4F','5F','6F','RF'][floor(y)]
 b['role']={-126282:'slab',41918:'wall',210118:'stairs',378318:'landscape',714718:'dorm' if b['floor']=='3F' else 'sports'}[round(x)]
 b['titles']=list(dict.fromkeys(l for a,c,l in labels if x<=a<u and y<=c<v and (c-y)<16000))
Path('frames.json').write_text(json.dumps(frames,ensure_ascii=False,indent=2))
for b in sorted(frames,key=lambda b:(b['origin'][0],b['origin'][1])):
 print(b['role'],b['floor'],b['titles'])
