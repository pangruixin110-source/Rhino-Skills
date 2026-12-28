import numpy as np,json
from pathlib import Path
from collections import Counter
r=Path('.//artifacts/south-rhino-facade-20261112');s=r.parent/'south-skp-analysis-20261112';reg=json.load(open(r/'registration-candidates.json'))['candidates'][0];R=np.array(reg['R']);t=np.array(reg['translation']);z=np.load(s/'main-geometries.npz');items=json.load(open(s/'main-meshes.json'))['instances'];areas={'teaching':Counter(),'dorm':Counter()}
for x in items:
 xf=np.array(x['world_transform_inches']);v=(z['v'+str(x['geometry_index'])]@xf[:3,:3].T+xf[:3,3])*25.4;v[:,:2]=v[:,:2]@R.T+t;f=z['f'+str(x['geometry_index'])];tri=v[f];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);a=np.linalg.norm(n,axis=1)/2;c=tri.mean(1);mask=(abs(n[:,2])>.99999*np.linalg.norm(n,axis=1))&(a>10000)
 for pp,aa in zip(c[mask],a[mask]):
  zone='dorm' if 80000<pp[0]<101200 and 87500<pp[1]<104000 else 'teaching';areas[zone][round(float(pp[2]),1)]+=float(aa/1e6)
for zone,c in areas.items():print(zone,sorted(c.most_common(30)))
json.dump({k:dict(v) for k,v in areas.items()},open(r/'su-elevations.json','w'),indent=2)
