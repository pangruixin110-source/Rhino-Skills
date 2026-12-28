import json,numpy as np,itertools
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
w=Path(__file__).resolve().parent;j=json.loads((w/'plans.json').read_text());g=j['grand'];b=g['basis'];O=np.array(b['O']);U=np.array(b['U']);V=np.array(b['V']);dx=j['dx'];fs=[]
for i,f in enumerate(g['base_faces']):
 if f['kind']!='riser':continue
 fs.append(('base'+str(i),np.array([[*(O+U*x+V*y+[dx,0]),z]for x,y,z in f['outer']]),f))
for i,f in enumerate(g['side_faces']):
 p=np.array(f['outer']);t=[(a[0]-dx-O[0])*V[0]+(a[1]-O[1])*V[1]for a in p[:2]]
 if f['region']in[22,32]and all(abs(t-8550.0378)<.01 for t in t):continue
 fs.append(('side'+str(i),p,f))
rows=[];total=0
for (ka,a,fa),(kb,b,fb)in itertools.combinations(fs,2):
 u=a[1,:2]-a[0,:2];u/=np.linalg.norm(u);n=np.array([-u[1],u[0]]);d=a[0,:2]@n
 if max(abs(b[:,:2]@n-d))>.001:continue
 pa=Polygon(np.c_[a[:,:2]@u,a[:,2]]);pb=Polygon(np.c_[b[:,:2]@u,b[:,2]]);over=pa.intersection(pb).area
 if over>.1:rows.append((ka,kb,over,fa.get('regions'),fb.get('region')));total+=over
print('overlaps',rows,'total',total)
