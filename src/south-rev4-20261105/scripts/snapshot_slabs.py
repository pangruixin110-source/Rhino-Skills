import Rhino,json
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';rows=[]
for o in doc.Objects:
 if o.Attributes.GetUserString('AIRole')!='slab_finish_200':continue
 g=o.Geometry
 for face in g.Faces:
  b=face.GetBoundingBox(True)
  if abs(b.Max.Z-b.Min.Z)>.01:continue
  if abs(b.Min.Z-g.GetBoundingBox(True).Max.Z)>.01:continue
  rings=[]
  for lo in face.Loops:
   c=lo.To3dCurve();pc=c.ToPolyline(.1,.01,0,0);ok,ps=pc.TryGetPolyline();rings.append({'outer':str(lo.LoopType)=='Outer','points':[[p.X,p.Y] for p in ps]})
  rows.append({'id':str(o.Id),'f':o.Attributes.GetUserString('AIFloor'),'rings':rings})
json.dump(rows,open(r+'slab-current-rings.json','w'));result=len(rows)
