from align import *
for o in b.Objects:
 if o.Attributes.LayerIndex!=39:continue
 g=o.Geometry
 bb=g.GetBoundingBox()
 p=lambda q:[round(q.X,2),round(q.Y,2),round(q.Z,2)]
 print(o.Attributes.Id,p(bb.Min),p(bb.Max),[p(v.Location) for v in g.Vertices][:32])
