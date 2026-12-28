import numpy as np,json
from pathlib import Path
from collections import defaultdict,Counter
from scipy.spatial import cKDTree
from shapely.geometry import shape,LineString
from shapely.ops import unary_union
from shapely import build_area,constrained_delaunay_triangles,set_precision
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');rows=json.load(open(r/'fallback.json'));raw=(r/'fallback.bin').read_bytes();state=json.load(open(r/'build-state.json'));wanted={x['instance_index'] for x in state['failures']};stream=open(r/'capped-fallback.bin','wb');out=[]
def weld(tris):
 v,idx=np.unique(np.round(np.array(tris).reshape(-1,3),5),axis=0,return_inverse=True);parents=np.arange(len(v))
 def root(a):
  while parents[a]!=a:parents[a]=parents[parents[a]];a=parents[a]
  return a
 for a,b in cKDTree(v).query_pairs(.001):parents[root(b)]=root(a)
 ids=np.array([root(a) for a in range(len(v))]);idx=ids[idx];f=idx.reshape(-1,3);good=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>1e-6;return v,f[good]
def conform(v,f):
 for cycle in range(5):
  edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);unique,counts=np.unique(edges,axis=0,return_counts=True);naked=unique[counts==1];changes={}
  for a,b in naked:
   d=v[b]-v[a];dd=d@d
   if dd<1e-12:continue
   ts=(v-v[a])@d/dd;err=np.linalg.norm(v-v[a]-ts[:,None]*d,axis=1);inside=np.flatnonzero((ts>1e-10)&(ts<1-1e-10)&(err<.0015))
   if len(inside):changes[(int(a),int(b))]=list(inside[np.argsort(ts[inside])])
  if not changes:break
  new=[]
  for tri in f:
   split=False
   for j in range(3):
    a,b,c=map(int,[tri[j],tri[(j+1)%3],tri[(j+2)%3]]);key=tuple(sorted([a,b]))
    if key in changes:
     ids=changes[key] if a<b else list(reversed(changes[key]));seq=[a]+ids+[b];new.extend([[x,y,c] for x,y in zip(seq,seq[1:])]);split=True;break
   if not split:new.append(tri.tolist())
  f=np.array(new,dtype=int)
 return v,f
for row in rows:
 if row['instance_index'] not in wanted:continue
 o=row['offset'];v=np.frombuffer(raw,dtype='<f8',count=row['vertices']*3,offset=o).reshape(-1,3);f=np.frombuffer(raw,dtype='<i4',count=row['triangles']*3,offset=o+row['vertices']*24).reshape(-1,3);v,f=conform(v,f);edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,c=np.unique(edges,axis=0,return_counts=True);naked=e[c==1];piece=row['piece'];P=shape(piece['allowed_local']);planes=[(np.array([0.,0,1]),piece['zmin']),(np.array([0.,0,1]),piece['zmax'])]
 def loops(p):
  if p.geom_type=='Polygon':return [p.exterior,*p.interiors]
  return [z for p in getattr(p,'geoms',[]) for z in loops(p)]
 for ring in loops(P):
  co=list(ring.coords)
  for aa,bb in zip(co,co[1:]):
   d=np.array(bb)-aa;n=np.r_[-d[1],d[0],0.];ln=np.linalg.norm(n)
   if ln>1e-8:n/=ln;planes.append((n,float(n[:2]@aa)))
 groups=defaultdict(list);unmatched=[]
 for a,b in naked:
  errors=[max(abs(v[a]@n-d),abs(v[b]@n-d)) for n,d in planes];k=int(np.argmin(errors))
  if errors[k]<.002:groups[k].append((a,b))
  else:unmatched.append((a,b,min(errors)))
 caps=[]
 for k,es in groups.items():
  n,d=planes[k];origin=n*d;u=np.array([1.,0,0]) if abs(n[2])>.9 else np.array([-n[1],n[0],0]);w=np.cross(n,u);lines=[LineString(np.column_stack([(v[[a,b]]-origin)@u,(v[[a,b]]-origin)@w])) for a,b in es];area=build_area(unary_union([set_precision(line,.0001) for line in lines]))
  for tri in constrained_delaunay_triangles(area).geoms:
   xy=np.array(tri.exterior.coords)[:3];caps.append(origin+xy[:,0,None]*u+xy[:,1,None]*w)
 vv,ff=weld(list(v[f])+caps);vv,ff=conform(vv,ff);_,keep=np.unique(np.sort(ff,axis=1),axis=0,return_index=True);ff=ff[np.sort(keep)];e,c=np.unique(np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1),axis=0,return_counts=True);closed=bool((c==2).all());off=stream.tell();stream.write(vv.astype('<f8').tobytes());stream.write(ff.astype('<i4').tobytes());z=dict(row,offset=off,vertices=len(vv),triangles=len(ff),topologically_closed=closed,naked=int((c==1).sum()),nonmanifold=int((c>2).sum()),unmatched_edges=len(unmatched));out.append(z);print(row['source_index'],row['piece_index'],'caps',len(caps),'closed',closed,'naked',int((c==1).sum()),'unmatched',len(unmatched),flush=True)
stream.close();json.dump(out,open(r/'capped-fallback.json','w'),indent=2)
