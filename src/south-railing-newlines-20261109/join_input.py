import Rhino,json
from pathlib import Path
from System.Drawing import Color
rg=Rhino.Geometry;out=Path('.//artifacts/south-railing-newlines-20261109');objs=list(doc.Objects)
if len(objs)!=4 or not all(isinstance(o.Geometry,rg.Curve) for o in objs):raise Exception('Input count/type changed')
crc={str(o.Id):int(o.Geometry.DataCRC(0)) for o in objs};cs=list(rg.Curve.JoinCurves([o.Geometry.DuplicateCurve() for o in objs],.001))
if len(cs)!=1:raise Exception('Input does not join as one path')
c=cs[0]
if c.PointAtStart.X>c.PointAtEnd.X:c.Reverse()
parent=Rhino.DocObjects.Layer();parent.Name='ref';pi=doc.Layers.Add(parent)
l=Rhino.DocObjects.Layer();l.Name='原始路径连接';l.ParentLayerId=doc.Layers[pi].Id;li=doc.Layers.Add(l)
if min(pi,li)<0:raise Exception('Layer failed')
a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li;a.Name='四段原线连续路径';a.SetUserString('role','joined-input-path');id=doc.Objects.AddCurve(c,a)
doc.Layers[li].IsVisible=False;doc.Layers[li].SetPersistentVisibility(False);doc.Layers[li].CommitChanges()
result={'joined_id':str(id),'source_crc':crc,'length':c.GetLength(),'start':[c.PointAtStart.X,c.PointAtStart.Y,c.PointAtStart.Z],'end':[c.PointAtEnd.X,c.PointAtEnd.Y,c.PointAtEnd.Z]};(out/'input-state.json').write_text(json.dumps(result,indent=2))
