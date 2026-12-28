import json,numpy as np
from pathlib import Path
from shapely.geometry import Polygon,shape,mapping
from shapely.ops import unary_union
from collections import defaultdict
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');src=r.parent/'south-rhino-facade-20261112';rows=json.load(open(r/'capped-fallback.json'));raw=(r/'capped-fallback.bin').read_bytes();out=[];stream=open(r/'last-closed.bin','wb')
for row in rows:
 if row['source_index'] in [1777,1794]:continue
 o=row['offset'];v=np.frombuffer(raw,dtype='<f8',count=row['vertices']*3,offset=o).reshape(-1,3);f=np.frombuffer(raw,dtype='<i4',count=row['triangles']*3,offset=o+row['vertices']*24).reshape(-1,3);parts=[f]
 if row['source_index']==1684:
  edges=defaultdict(list)
  for k,t in enumerate(f):
   for a,b in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]:edges[tuple(sorted((a,b)))].append(k)
  a=[];b=[]
  for ids in edges.values():
   if len(ids)==2:a.extend(ids);b.extend(ids[::-1])
  n,lab=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(f),len(f))),directed=False);parts=[f[lab==i] for i in range(n)];patch=min(parts,key=len);parts=[np.vstack([p,patch]) for p in parts if len(p)>len(patch)]
 for ff in parts:
  e,c=np.unique(np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1),axis=0,return_counts=True);assert (c==2).all();off=stream.tell();stream.write(v.astype('<f8').tobytes());stream.write(ff.astype('<i4').tobytes());out.append(dict(row,offset=off,vertices=len(v),triangles=len(ff),topologically_closed=True))
stream.close();json.dump(out,open(r/'last-closed.json','w'),indent=2)
data=json.load(open(src/'facade-adapted.json'));raw=(src/'facade-adapted.bin').read_bytes();plans=json.load(open(r/'edge-plan.json'));extrusions=[]
for idx in [1777,1794]:
 item=next(x for x in data['instances'] if x['source_index']==idx);row=next(x for x in plans if x['source_index']==idx);g=data['geometries'][item['geometry_index']];o=g['offset'];v=np.frombuffer(raw,dtype='<f8',count=g['vertices']*3,offset=o).reshape(-1,3)+item['origin_mm'];f=np.frombuffer(raw,dtype='<i4',count=g['triangles']*3,offset=o+g['vertices']*24).reshape(-1,3);assert len(np.unique(v[:,2]))==2;piece=row['pieces'][0];v[:,:2]+=piece['shift_xy'];F=unary_union([Polygon(tri[:,:2]) for tri in v[f] if Polygon(tri[:,:2]).area>1e-6]);F=F.intersection(shape(piece['allowed_local']));extrusions.append({'instance_index':row['instance_index'],'source_index':idx,'geometry':mapping(F),'piece':piece})
json.dump(extrusions,open(r/'last-extrusions.json','w'),indent=2);print('closed mesh pieces',len(out),'extrusions',len(extrusions))
