import Rhino,System,json
from pathlib import Path
from System.Drawing import Color
G=Rhino.Geometry
W=Path('.//artifacts')
out=W/'south-bench-cad-20261209'
src=W/'south-bench/20261201-南方某小学-景观长椅-视图修订版.3dm'
d=__rhino_doc__
assert not d.Path and d.Objects.Count==0
f=Rhino.FileIO.File3dm.Read(str(src))
assert f.Settings.ModelUnitSystem==Rhino.UnitSystem.Millimeters
defs={x.Id:x for x in f.AllInstanceDefinitions}
objs={o.Attributes.ObjectId:o for o in f.Objects}
body=[]
def walk(o,x):
 g=o.Geometry
 if isinstance(g,G.InstanceReferenceGeometry):
  for i in defs[g.ParentIdefId].GetObjectIds():walk(objs[i],x*g.Xform)
 else:
  q=g.Duplicate()
  assert q.Transform(x) and q.IsValid
  body.append(q)
for o in f.Objects:
 if not o.Attributes.IsInstanceDefinitionObject:walk(o,G.Transform.Identity)
assert len(body)==37,len(body)
d.ModelUnitSystem=Rhino.UnitSystem.Millimeters
d.ModelAbsoluteTolerance=.01
lt=Rhino.DocObjects.Linetype()
lt.Name='BENCH-HIDDEN'
lt.AppendSegment(45,True)
lt.AppendSegment(25,False)
li=d.Linetypes.Add(lt)
assert li>=0
def layer(name,color,hidden=False):
 l=Rhino.DocObjects.Layer()
 l.Name=name;l.Color=color
 if hidden:l.LinetypeIndex=li
 k=d.Layers.Add(l);assert k>=0
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=k
 return a
labels=layer('BENCH-ANNOTATION',Color.Black)
layout=[('FRONT','Front',0,0),('TOP','Top',0,1250),('RIGHT','Right',5400,0)]
summary={}
for label,proj,x,y in layout:
 vp=Rhino.Display.RhinoViewport()
 enum=getattr(Rhino.Display.DefinedViewportProjection,proj)
 vp.SetProjection(enum,proj,False)
 assert vp.IsParallelProjection
 h=G.HiddenLineDrawingParameters()
 h.AbsoluteTolerance=.01
 h.IncludeHiddenCurves=True
 h.IncludeTangentEdges=False
 h.IncludeTangentSeams=False
 h.Flatten=True
 h.SetViewport(vp)
 for i,g in enumerate(body):h.AddGeometry(g,i)
 hld=G.HiddenLineDrawing.Compute(h,True)
 assert hld
 buckets={'Visible':[],'Hidden':[]}
 for s in hld.Segments:
  kind=str(s.SegmentVisibility)
  if kind not in buckets or s.CurveGeometry is None:continue
  g=s.CurveGeometry.DuplicateCurve()
  if g.GetLength()>.009:buckets[kind].append(g)
 bb=G.BoundingBox.Empty
 for g in buckets['Visible']:bb.Union(g.GetBoundingBox(True))
 assert bb.IsValid
 width,height=bb.Max.X-bb.Min.X,bb.Max.Y-bb.Min.Y
 expected={'FRONT':(4800,854),'TOP':(4800,635),'RIGHT':(635,854)}[label]
 assert abs(width-expected[0])<.05 and abs(height-expected[1])<.05,(label,width,height)
 for k,curves in buckets.items():
  attr=layer(f'BENCH-{label}-{k.upper()}',Color.FromArgb(92,92,92) if k=='Hidden' else Color.Black,k=='Hidden')
  for g in curves:
   assert g.Transform(G.Transform.Translation(x-bb.Min.X,y-bb.Min.Y,0))
   assert g.Transform(G.Transform.PlanarProjection(G.Plane.WorldXY))
   assert d.Objects.AddCurve(g,attr)!=System.Guid.Empty
 text=G.TextEntity()
 text.Plane=G.Plane(G.Point3d(x,y-155,0),G.Vector3d.ZAxis)
 text.PlainText=label+' VIEW'
 text.TextHeight=75
 assert d.Objects.AddText(text,labels)!=System.Guid.Empty
 summary[label]={'width':width,'height':height,'visible':len(buckets['Visible']),'hidden':len(buckets['Hidden'])}
file=out/'20261201-南方某小学-景观长椅-三视图.dwg'
assert not file.exists()
o=Rhino.FileIO.FileDwgWriteOptions()
assert Rhino.FileIO.FileDwg.Write(str(file),d,o) and file.stat().st_size>0
(out/'export-qa.json').write_text(json.dumps(dict(source=str(src),solids=len(body),views=summary,version=str(Rhino.RhinoApp.Version),dwg=str(file)),ensure_ascii=False,indent=2))
print(json.dumps(summary))
