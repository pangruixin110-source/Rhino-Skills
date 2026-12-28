import rhino3dm as r, numpy as np, json
from pathlib import Path
from shapely.geometry import Polygon
b=r.File3dm.Read(str(next((Path.home()/'Desktop/rhino建模文件/南方某小学').glob('*重建-第3次修改-Rhino8.3dm'))))
ground=[]
for o in b.Objects:
 if b.Layers[o.Attributes.LayerIndex].FullPath!='本人建模::地形':continue
 for f in o.Geometry.Faces:
  m=f.GetMesh(r.MeshType.Render)
  if m is None:continue
  ground.append(m)
print(len(ground),sum(len(m.Faces) for m in ground))
T=[]
for m in ground:
 for a,b,c,d in m.Faces:
  for tr in [(a,b,c)]+([(a,c,d)] if c!=d else []):
   T.append([(m.Vertices[i].X,m.Vertices[i].Y,m.Vertices[i].Z) for i in tr])
if T:
 t=np.array(T); amin=t.min(axis=1);amax=t.max(axis=1)
 def grade(x,y):
  valid=(amin[:,0]<=x)&(x<=amax[:,0])&(amin[:,1]<=y)&(y<=amax[:,1])&(amax[:,2]<100)
  z=[]
  for a,b,c in t[valid]:
   mat=np.array([b[:2]-a[:2],c[:2]-a[:2]]).T
   if abs(np.linalg.det(mat))<.01:continue
   u,v=np.linalg.solve(mat,[x-a[0],y-a[1]])
   if u>=-1e-6 and v>=-1e-6 and u+v<=1.000001:z.append(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))
  return round(max(z),1) if z else None
 for s in json.loads(Path('plan.json').read_text())['solids']:
  if s['kind']!='实墙或基座':continue
  p=Polygon(s['xy']).representative_point()
  z=grade(p.x,p.y)
  print(s['side'],int(p.x),int(p.y),int(min(s['low'])),int(max(s['high'])),z)
for x,y0,y1 in [(16823,38630,61215),(12540,38630,109400)]:
 print(x,[(y,grade(x,y)) for y in range(y0,y1,1000)])
