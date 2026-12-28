import json,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from collections import Counter
r=Path('.//artifacts/south-rhino-facade-20261112');s=r.parent/'south-skp-analysis-20261112';items=json.load(open(s/'main-meshes.json'))['instances'];z=np.load(s/'main-geometries.npz');p=[]
for x in items:
 if x['definition']!='COL-S-600x600':continue
 xf=np.array(x['world_transform_inches']);v=(z['v'+str(x['geometry_index'])]@xf[:3,:3].T+xf[:3,3])*25.4;p.append((v.min(0)+v.max(0))/2)
p=np.unique(np.round(np.array(p)[:,:2],1),axis=0);rows=json.load(open(r/'baseline.json'));q=np.unique(np.round(np.array([np.mean(x['bbox'],axis=0)[:2] for x in rows if x['role']=='column_solid']),1),axis=0);tree=cKDTree(q);results=[]
for rot90 in range(4):
 a=-np.arctan2(.1250366041725991,6.091068860629656)+rot90*np.pi/2;R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);pp=[联系信息已移除];diff=(q[:,None,:]-pp[None,:,:]).reshape(-1,2);keys=np.round(diff/200).astype(int);counts=Counter(map(tuple,keys));peaks=counts.most_common(15)
 for key,c in peaks:
  t=np.array(key)*200.;dist,ind=tree.query(pp+t);good=dist<500
  if good.sum():t=np.median(q[ind[good]]-pp[good],axis=0)
  dist,ind=tree.query(pp+t);results.append({'angle':a,'translation':t.tolist(),'match_5mm':int((dist<5).sum()),'match_100mm':int((dist<100).sum()),'match_500mm':int((dist<500).sum()),'median':float(np.median(dist)),'R':R.tolist()})
results.sort(key=lambda x:(-x['match_100mm'],x['median']));json.dump({'source_columns':p.tolist(),'target_columns':q.tolist(),'candidates':results},open(r/'registration-candidates.json','w'),indent=2);print(json.dumps({'sources':len(p),'targets':len(q),'best':results[:4]}))
