import analyze as a
import numpy as np,json,time,shutil
from collections import Counter
r=a.r;shutil.copy2(r/'relationships.json',r/'relationships-initial.json');t=time.time();extra=0;refined=0;changed=[]
for i,rec in enumerate(a.records):
 if rec['min_sample_surface_distance_mm']<=50:continue
 v,f=a.world['facade'][i];edges=np.unique(np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0);pts=[]
 for j,k in edges:
  length=np.linalg.norm(v[j]-v[k]);n=min(100,int(np.ceil(length/500)))
  if n>1:pts.extend(v[j]+(v[k]-v[j])*u for u in np.arange(1,n)/n)
 pts.extend(v[f].mean(1));pts=np.unique(np.round(np.array(pts),5),axis=0);found=[]
 for p in pts:
  dist,k,q,fi=a.closest(p);found.append({'point_mm':p.tolist(),'distance_mm':dist,'main_mesh_index':k,'main_path':a.meta['main'][k]['path'],'closest_point_mm':q.tolist(),'main_triangle':fi})
  if dist<.01:break # One verified point of coincidence suffices to reject an unsupported-global-gap inference.
 initial=rec['min_sample_surface_distance_mm'];rec['initial_min_sample_distance_mm']=initial;rec['samples'].extend(found);ds=np.array([p['distance_mm'] for p in rec['samples']]);best=min(rec['samples'],key=lambda x:x['distance_mm']);rec.update(sample_count=len(ds),min_sample_surface_distance_mm=float(ds.min()),median_sample_surface_distance_mm=float(np.median(ds)),max_sample_surface_distance_mm=float(ds.max()),fraction_samples_within_1mm=float((ds<=1).mean()),nearest_main_path=best['main_path'],nearest_pair=best,distance_category='sample_contact_<=1mm' if ds.min()<=1 else ('sample_near_1_to_50mm' if ds.min()<=50 else ('sample_gap_50_to_200mm' if ds.min()<=200 else 'sample_gap_over_200mm')),refinement='source triangle edges <=500mm sample spacing, plus face triangle centroids; stop once an exact sample contact is found')
 extra+=len(found);refined+=1
 if initial-rec['min_sample_surface_distance_mm']>1:changed.append({'inventory_index':rec['facade_inventory_index'],'before':initial,'after':rec['min_sample_surface_distance_mm']})
 if refined%50==0:print('refined',refined,'extra',extra,'seconds',round(time.time()-t,1),flush=True)
(r/'relationships.json').write_text(json.dumps(a.records,ensure_ascii=False),encoding='utf-8');summary=json.load(open(r/'analysis-summary.json'));summary.update(categories=dict(Counter(x['distance_category'] for x in a.records)),sample_count=sum(x['sample_count'] for x in a.records),refined_instances=refined,extra_samples=extra,changed_minima=changed,maximum_of_minima_mm=max(x['min_sample_surface_distance_mm'] for x in a.records));(r/'analysis-summary.json').write_text(json.dumps(summary,indent=2));print('FINAL',json.dumps({k:v for k,v in summary.items() if k!='changed_minima'}),flush=True)
