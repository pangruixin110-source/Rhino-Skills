from plot import *
from pathlib import Path
import numpy as np
src=next(x for l,x in groups['B'] if l==6 and len(x)==9)
print('src',src)
base=next((Path.home()/'Desktop/rhino建模文件/南方某小学').glob('*重建-第3次修改-Rhino8.3dm'))
b=r.File3dm.Read(str(base))
print('base',len(b.Objects),b.ArchiveVersion)
P=np.array(src[:-1]); lens=np.linalg.norm(P-np.roll(P,-1,axis=0),axis=1)
for o in b.Objects:
 g=o.Geometry
 if not isinstance(g,r.Curve) or not g.IsClosed:continue
 p=g.TryGetPolyline()
 if p is None or len(p)!=len(src):continue
 Q=np.array([(q.X,q.Y) for q in p][:-1])
 for pts in (Q,Q[::-1]):
  for i in range(len(P)):
   q=np.roll(pts,i,axis=0)
   err=np.max(abs(np.linalg.norm(q-np.roll(q,-1,axis=0),axis=1)-lens))
   if err<10:
    pc=P-P.mean(0);qc=q-q.mean(0)
    u,s,vt=np.linalg.svd(pc.T@qc);R=u@vt
    print(o.Attributes.Id,b.Layers[o.Attributes.LayerIndex].FullPath,err,R,q.mean(0)-P.mean(0)@R,np.max(abs(pc@R-qc)),q.tolist())
