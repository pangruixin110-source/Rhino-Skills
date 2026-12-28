import numpy as np,json,heapq,time,csv
from pathlib import Path
from scipy.spatial import cKDTree
from collections import Counter
r=Path('.//artifacts/south-skp-analysis-20261112');world={};meta={};topology={};t=time.time()
for label in ['facade','main']:
 items=json.load(open(r/(label+'-meshes.json'),encoding='utf-8'))['instances'];z=np.load(r/(label+'-geometries.npz'));geo={};out=[]
 for item in items:
  key=item['geometry_index']
  if key not in geo:
   v=z['v'+str(key)];f=z['f'+str(key)];geo[key]=(v,f)
   if label=='facade':
    _,idx=np.unique(np.round(v*25.4,4),axis=0,return_inverse=True);ff=idx[f];edges=np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1);_,counts=np.unique(edges,axis=0,return_counts=True);topology[key]={'triangles':len(f),'boundary_edges':int((counts==1).sum()),'nonmanifold_edges':int((counts>2).sum()),'welded_closed_direct_geometry':bool(len(f)>0 and (counts==2).all())}
  v,f=geo[key];xf=np.array(item['world_transform_inches']);pts=(v@xf[:3,:3].T+xf[:3,3])*25.4;out.append((pts,f));item['actual_direct_bbox_mm']=[pts.min(0).tolist(),pts.max(0).tolist()]
 world[label]=out;meta[label]=items
 print('world',label,len(out),flush=True)
# Actual mesh vertex comparison tests coordinate consistency without moving either model.
mverts=np.unique(np.round(np.vstack([v for v,f in world['main']]),4),axis=0);tree=cKDTree(mverts);fv=np.unique(np.round(np.vstack([v for v,f in world['facade']]),4),axis=0);vd,vi=tree.query(fv,workers=-1);matches=vd<.1
alignment={'transform_applied':np.eye(4).tolist(),'facade_unique_vertices':len(fv),'main_local_unique_vertices':len(mverts),'within_0_1mm':int(matches.sum()),'within_1mm':int((vd<1).sum()),'within_10mm':int((vd<10).sum()),'nearest_vertex_percentiles_mm':np.percentile(vd,[0,25,50,75,90,95,100]).tolist(),'coincident_bounds_mm':[fv[matches].min(0).tolist(),fv[matches].max(0).tolist()] if matches.any() else None}
json.dump(alignment,open(r/'alignment.json','w'),indent=2);print('alignment',alignment,flush=True)
# BVH over exact world-space direct-geometry instance boxes. Leaf distances use triangles, not boxes.
mb=np.array([x['actual_direct_bbox_mm'] for x in meta['main']]);cent=mb.mean(1);nodes=[]
def build(ids):
 index=len(nodes);lo=mb[ids,0].min(0);hi=mb[ids,1].max(0);nodes.append(None)
 if len(ids)<=8:nodes[index]=(lo,hi,ids,None,None)
 else:
  axis=np.ptp(cent[ids],axis=0).argmax();ids=ids[np.argsort(cent[ids,axis])];half=len(ids)//2;l=build(ids[:half]);rr=build(ids[half:]);nodes[index]=(lo,hi,None,l,rr)
 return index
build(np.arange(len(mb)));tricache={}
def bboxdist2(p,lo,hi):q=np.maximum(np.maximum(lo-p,p-hi),0);return float(q@q)
def trinearest(p,verts,faces):
 # Projection into triangle plane plus all edge closest points handles inside/outside and degenerate triangles.
 a=verts[faces[:,0]];b=verts[faces[:,1]];c=verts[faces[:,2]];ab=b-a;ac=c-a;ap=p-a;n=np.cross(ab,ac);nn=np.einsum('ij,ij->i',n,n);dot=np.einsum('ij,ij->i',ap,n);proj=p-n*(dot/np.maximum(nn,1e-30))[:,None];v=proj-a;d00=np.einsum('ij,ij->i',ab,ab);d01=np.einsum('ij,ij->i',ab,ac);d11=np.einsum('ij,ij->i',ac,ac);d20=np.einsum('ij,ij->i',v,ab);d21=np.einsum('ij,ij->i',v,ac);den=d00*d11-d01*d01;u=(d11*d20-d01*d21)/np.maximum(den,1e-30);w=(d00*d21-d01*d20)/np.maximum(den,1e-30);inside=(u>=-1e-10)&(w>=-1e-10)&(u+w<=1+1e-10)&(nn>1e-20);dist=np.full(len(faces),np.inf);points=proj.copy();dist[inside]=dot[inside]**2/nn[inside]
 for aa,bb in [(a,b),(b,c),(c,a)]:
  e=bb-aa;tt=np.clip(np.einsum('ij,ij->i',p-aa,e)/np.maximum(np.einsum('ij,ij->i',e,e),1e-30),0,1);pp=aa+tt[:,None]*e;dd=np.einsum('ij,ij->i',pp-p,pp-p);better=dd<dist;dist[better]=dd[better];points[better]=pp[better]
 k=dist.argmin();return float(dist[k]),points[k],int(k)
def closest(p):
 best=float('inf');owner=-1;point=None;face=-1;heap=[(0.,0)]
 while heap:
  lower,i=heapq.heappop(heap)
  if lower>best+1e-12:break
  lo,hi,ids,l,rr=nodes[i]
  if ids is None:
   for j in [l,rr]:
    dd=bboxdist2(p,nodes[j][0],nodes[j][1])
    if dd<=best+1e-12:heapq.heappush(heap,(dd,j))
  else:
   order=sorted([(bboxdist2(p,mb[k,0],mb[k,1]),k) for k in ids])
   for dd,k in order:
    if dd>best+1e-12:break
    v,f=world['main'][k];d,q,fi=trinearest(p,v,f)
    if d<best:best=d;point=q;owner=int(k);face=fi
    if best<1e-12:return 0.,owner,point,face
 return float(np.sqrt(best)),owner,point,face
records=[]
for i,((v,f),item) in enumerate(zip(world['facade'],meta['facade'])):
 unique=np.unique(np.round(v,6),axis=0);inds=set()
 for ax in range(3):inds.add(int(unique[:,ax].argmin()));inds.add(int(unique[:,ax].argmax()))
 # add spread vertices, all samples lie on actual source geometry
 inds.update(np.linspace(0,len(unique)-1,min(6,len(unique)),dtype=int).tolist());samples=unique[sorted(inds)];found=[]
 for p in samples:
  dist,k,q,fi=closest(p);found.append({'point_mm':p.tolist(),'distance_mm':dist,'main_mesh_index':k,'main_path':meta['main'][k]['path'],'closest_point_mm':q.tolist(),'main_triangle':fi})
 ds=np.array([x['distance_mm'] for x in found]);best=min(found,key=lambda x:x['distance_mm']);bbox=np.array(item['actual_direct_bbox_mm']);rec={'facade_mesh_index':i,'facade_inventory_index':item['index'],'facade_path':item['path'],'definition':item['definition'],'material':item['material'],'bbox_mm':bbox.tolist(),'dimensions_world_aabb_mm':(bbox[1]-bbox[0]).tolist(),'topology_direct':topology[item['geometry_index']],'sample_count':len(found),'min_sample_surface_distance_mm':float(ds.min()),'median_sample_surface_distance_mm':float(np.median(ds)),'max_sample_surface_distance_mm':float(ds.max()),'fraction_samples_within_1mm':float((ds<=1).mean()),'nearest_main_path':best['main_path'],'nearest_pair':best,'samples':found,'distance_category':'sample_contact_<=1mm' if ds.min()<=1 else ('sample_near_1_to_50mm' if ds.min()<=50 else ('sample_gap_50_to_200mm' if ds.min()<=200 else 'sample_gap_over_200mm'))};records.append(rec)
 if i%100==0:
  print('progress',i,'elapsed',round(time.time()-t,1),flush=True);(r/'analysis-progress.json').write_text(json.dumps({'done':i,'total':len(meta['facade'])}),encoding='utf-8')
(r/'relationships.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf-8');summary={'facade_direct_meshes':len(records),'main_selected_meshes':len(meta['main']),'categories':dict(Counter(x['distance_category'] for x in records)),'direct_meshes_closed':sum(x['topology_direct']['welded_closed_direct_geometry'] for x in records),'sample_distance_extrema_mm':[min(x['min_sample_surface_distance_mm'] for x in records),max(x['min_sample_surface_distance_mm'] for x in records)],'sample_count':sum(x['sample_count'] for x in records),'seconds':time.time()-t,'caveat':'Distances are exact point-to-triangle minima for selected actual source samples; not complete mesh/mesh clearance or construction joint validation.'};(r/'analysis-summary.json').write_text(json.dumps(summary,indent=2));print('SUMMARY',json.dumps(summary),flush=True)
