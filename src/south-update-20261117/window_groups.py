import Rhino,json
G=Rhino.Geometry;r='.//artifacts/south-update-20261117/';f=Rhino.FileIO.File3dm.Read(r+'imported-original.3dm');frames=json.load(open(r+'frames-texts.json'))['frames'];mapping={'B1':8,'GF':7,'1F':6,'2F':5,'3F':4,'4F':3,'5F':2,'6F':1};out={k:[] for k in mapping}
def leaves(g,xf):
 if isinstance(g,G.InstanceReferenceGeometry):
  d=f.InstanceDefinitions.FindId(g.ParentIdefId);a=[]
  for sid in d.GetObjectIds():a.extend(leaves(f.Objects.FindId(sid).Geometry,xf*g.Xform))
  return a
 h=g.Duplicate();h.Transform(xf);return [h]
def walk(o,xf):
 g=o.Geometry
 if not isinstance(g,G.InstanceReferenceGeometry):return
 d=f.InstanceDefinitions.FindId(g.ParentIdefId);x=xf*g.Xform
 if d.Name.upper().startswith('WINDOW'):
  curves=[c for c in leaves(g,xf) if isinstance(c,G.Curve)]
  if not curves:return
  b=G.BoundingBox.Empty
  for c in curves:b.Union(c.GetBoundingBox(True))
  p=b.Center
  for name,j in mapping.items():
   a,bb=frames[j]['bbox']
   if not(a[0]<=p.X<=bb[0] and a[1]<=p.Y<=bb[1]):continue
   rows=[]
   for c in curves:
    ok,ps=c.TryGetPolyline()
    if not ok:
     cc=c.ToPolyline(.1,.01,0,0);ok,ps=cc.TryGetPolyline()
    rows.append({'closed':c.IsClosed,'points':[[v.X-a[0],v.Y-a[1]] for v in ps]})
   out[name].append({'definition':d.Name,'curves':rows,'bbox':[[b.Min.X-a[0],b.Min.Y-a[1]],[b.Max.X-a[0],b.Max.Y-a[1]]]})
  return
 for sid in d.GetObjectIds():walk(f.Objects.FindId(sid),x)
for o in f.Objects:
 if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:walk(o,G.Transform.Identity)
json.dump(out,open(r+'window-groups.json','w'),ensure_ascii=False);result={k:len(v) for k,v in out.items()}
