import rhino3dm as r,collections,sys
f=r.File3dm.Read(sys.argv[1])
p=lambda p:tuple(round(x,1) for x in (p.X,p.Y,p.Z))
ds=collections.defaultdict(list)
for o in f.Objects: ds[o.Attributes.LayerIndex].append(o)
for l in f.Layers:
 oo=ds[l.Index]
 if not oo: continue
 if len(sys.argv)>2 and not any(x in l.FullPath for x in sys.argv[2:]):continue
 b=r.BoundingBox(1,1,1,0,0,0)
 for o in oo:
  try: b=r.BoundingBox.Union(b,o.Geometry.GetBoundingBox())
  except TypeError: pass
 print(l.Index,l.FullPath,len(oo),collections.Counter(type(o.Geometry).__name__ for o in oo),p(b.Min),p(b.Max))
 if len(sys.argv)==2:
  for o in oo:
   if 'Text' in type(o.Geometry).__name__:print(str(getattr(o.Geometry,'PlainText',getattr(o.Geometry,'Text','')))[:120])
