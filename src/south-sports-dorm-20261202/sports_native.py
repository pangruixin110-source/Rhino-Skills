import Rhino, json, System, math
from System.Drawing import Color
from pathlib import Path
G=Rhino.Geometry
r=Path('.//artifacts/south-sports-dorm-20261202')
cad=Rhino.FileIO.File3dm.Read(str(r/'cad-native.3dm'))
F=Rhino.FileIO.File3dm.Read(json.loads((r/'source-model.json').read_text())['path'])
src={str(o.Attributes.ObjectId):o for o in cad.Objects}
survey=json.loads((r/'cad-survey.json').read_text())['leaves']
frames={'GF':survey[next(i for i,o in enumerate(survey) if o['layer']=='建-图框' and -1930000<o['bbox'][0][1]<-1920000)]['bbox'][0],
        '2F':survey[next(i for i,o in enumerate(survey) if o['layer']=='建-图框' and -2260000<o['bbox'][0][1]<-2250000)]['bbox'][0]}
tol=.01
roles={
 'GF':('09b6f861-8ba2-4ec6-a514-d8de4fedf659',[('篮球场北',308),('篮球场南',310)]),
 '2F':('33c4b8ed-5e91-4de9-8e03-2385e6ea0b4c',[('主席台',1),('实心球场地',[13,22,19]),('篮球场',146),('足球场',156),('沙坑',162),('羽毛球场',147)])}
report={'groups':{},'new':[],'removed':[]}
ai=next(l for l in F.Layers if l.FullPath=='AI建模')
def layer(name,color,parent):
 l=Rhino.DocObjects.Layer()
 l.Name=name;l.ParentLayerId=parent.Id;l.Color=Color.FromArgb(*color)
 l.Id=System.Guid.NewGuid();F.Layers.Add(l)
 return next(q for q in F.Layers if q.Id==l.Id)
sports=layer('运动场分区',(145,150,157),ai)
colors={'篮球场北':(159,85,67),'篮球场南':(159,85,67),'篮球场':(159,85,67),'主席台':(151,152,159),'实心球场地':(170,138,99),'足球场':(91,137,76),'沙坑':(211,182,129),'羽毛球场':(65,128,127)}
def cv(indices,floor):
 ix=indices if isinstance(indices,list) else [indices]
 curves=[]
 for i in ix:
  o=survey[i]
  if not o['parent']:
   c=src[o['id']].Geometry.DuplicateCurve()
  else:
   c=G.PolylineCurve([G.Point3d(*p) for p in o['points']])
  curves.append(c)
 c=G.Curve.JoinCurves(curves,tol)[0] if len(curves)>1 else curves[0]
 x,y,_=frames[floor]
 assert c.Transform(G.Transform.Translation(-x,-y,0)) and c.IsClosed and c.IsValid
 return c
def make(c,lo,hi):
 q=c.DuplicateCurve();q.Transform(G.Transform.Translation(0,0,lo))
 face=G.Brep.CreatePlanarBreps(q,tol)[0]
 b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0,0,lo),G.Point3d(0,0,hi)),True)
 bb=b.GetBoundingBox(True);assert abs(bb.Min.Z-lo)<tol and abs(bb.Max.Z-hi)<tol, (lo,hi,bb.Min.Z,bb.Max.Z)
 if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
 assert b.IsSolid and b.IsValid
 return b
def vol(g):return abs(G.VolumeMassProperties.Compute(g).Volume)
def area(g):return G.AreaMassProperties.Compute(g).Area
def normalized(gs):
 out=[]
 for b in gs or []:
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
  assert b.IsSolid and b.IsValid
  out.append(b)
 return out
def add(g,template,fl,n,role,lay=None):
 a=template.Duplicate();a.ObjectId=System.Guid.NewGuid()
 if lay is not None:
  a.LayerIndex=lay.Index
  a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer
  a.Name=fl+'-'+n+'-'+role
 a.SetUserString('AIRun','south-sports-dorm-20261202')
 if lay is not None:a.SetUserString('AIRole',role)
 a.SetUserString('SourceCADMailUID','186')
 i=F.Objects.AddBrep(g,a);assert i!=System.Guid.Empty
 report['new'].append(dict(id=str(i),floor=fl,role=role,name=n))
 return i
for fl,(bid,items) in roles.items():
 obj=F.Objects.FindId(System.Guid(bid)); original=obj.Geometry
 if isinstance(original,G.Extrusion):original=original.ToBrep()
 bounds=original.GetBoundingBox(True);lo,hi=bounds.Min.Z,bounds.Max.Z
 rest=[original]
 info=[]
 cutlist=[]
 for name,ix in items:
  outline=cv(ix,fl);cut=make(outline,lo-100,hi+100)
  selected=[]
  newrest=[]
  expected=area(outline)*(hi-lo)
  for b in rest:
   matched=normalized(G.Brep.CreateBooleanIntersection(b,cut,tol))
   if not matched:
    top=[f.DuplicateFace(False) for f in b.Faces if abs(f.GetBoundingBox(True).Min.Z-hi)<tol]
    split=[p for face in top for p in face.Split(cut,tol) or []]
    chosen=[p for p in split if abs(area(p)-area(outline))<max(20,area(outline)*1e-5)]
    if chosen and len(split)>=2:
     def to_solid(p):
      assert p.Faces.Count==1
      return normalized([p.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0,0,hi),G.Point3d(0,0,lo)),True)])[0]
     matched=[to_solid(p) for p in chosen]
     other=[to_solid(p) for p in split if p not in chosen]
     v=sum(map(vol,matched))
     assert abs(sum(map(vol,other))+v-vol(b))<max(10,vol(b)*1e-7)
     selected.extend(matched);newrest.extend(other);continue
    newrest.append(b);continue
   v=sum(map(vol,matched))
   if v<1:
    newrest.append(b);continue
   other=normalized(G.Brep.CreateBooleanDifference(b,cut,tol))
   assert abs(sum(map(vol,other))+v-vol(b))<max(10,vol(b)*1e-7),(fl,name,v,vol(b))
   selected.extend(matched);newrest.extend(other)
  expected=area(outline)*(hi-lo)
  actual=sum(map(vol,selected))
  assert abs(expected-actual)<max(20,expected*0.00001),(fl,name,expected,actual)
  typ=layer(name,colors[name],sports)
  for b in selected:add(b,obj.Attributes,fl,name,'sports_slab_region',typ)
  info.append(dict(name=name,area_mm2=area(outline),volume_mm3=actual,z=[lo,hi]))
  cutlist.append((name,outline,typ))
  rest=newrest
 for b in rest:add(b,obj.Attributes,fl,'原楼板余区','slab_remainder')
 assert F.Objects.Delete(obj.Attributes.ObjectId)
 report['removed'].append(bid)
 report['groups'][fl]=info
 if fl=='2F':
  gid='de68ef07-6603-454b-9fad-d5ca6b96c301';grass=F.Objects.FindId(System.Guid(gid))
  surface=grass.Geometry if isinstance(grass.Geometry,G.Brep) else grass.Geometry.ToBrep()
  remainder=[surface]
  surface_total=0
  for name,outline,lay in cutlist:
   z=surface.GetBoundingBox(True).Center.Z
   c=outline.DuplicateCurve();c.Transform(G.Transform.Translation(0,0,z))
   cutter=make(outline,z-50,z+50)
   left=[]; selected=[]
   for face in remainder:
    for b in face.Split(cutter,tol) or [face]:
     amp=G.AreaMassProperties.Compute(b);assert amp
     # Each field is simple and convex except the shot sector; its area centroid remains within it.
     if abs(amp.Area-area(outline))<max(10,area(outline)*.00001) and c.Contains(amp.Centroid,G.Plane(G.Point3d(0,0,z),G.Vector3d.ZAxis),tol)==G.PointContainment.Inside:selected.append(b)
     else:left.append(b)
   measured=sum(map(area,selected))
   assert abs(measured-area(outline))<max(10,area(outline)*.00001),(name,measured,area(outline))
   for b in selected:
    assert b.IsValid
    add(b,grass.Attributes,fl,name,'sports_finish_region',lay)
   remainder=left
   surface_total+=measured
  assert abs(sum(map(area,remainder))+surface_total-area(surface))<10
  for b in remainder:add(b,grass.Attributes,fl,'原草坪余区','sports_finish_remainder')
  assert F.Objects.Delete(grass.Attributes.ObjectId);report['removed'].append(gid)
output=r/'sports-partition-checkpoint.3dm'
assert not output.exists() and F.Write(str(output),8)
(r/'sports-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
result={'groups':report['groups'],'new':len(report['new']),'removed':report['removed']}
