import json,numpy as np,hashlib,struct
from pathlib import Path
from collections import Counter
r=Path('.//artifacts/south-rhino-facade-20261112');src=r.parent/'south-skp-analysis-20261112';reg=json.load(open(r/'registration-candidates.json'))['chosen'];R=np.array(reg['R']);t=np.array(reg['translation']);items=json.load(open(src/'facade-meshes.json'))['instances'];z=np.load(src/'facade-geometries.npz');base=26924.3957689
levels={'Teaching':([base,31724.3957689,35524.3957689,39324.3957689,43124.3957689,46924.3957689,50424.3957689],[0,4800,8600,12200,15800,19400,23000]),'Dormitory':([base,31724.3957689,36224.3957689,39824.3957689,43424.3957689,47024.3957689,50624.3957689],[0,3600,7200,10800,14400,18000,21600])}
def zmap(v,zone):
 a,b=map(np.array,levels[zone]);out=np.interp(v,a,b);out[v<a[0]]=v[v<a[0]]-a[0]+b[0];out[v>a[-1]]=v[v>a[-1]]-a[-1]+b[-1];return out
geos=[];hashes={};instances=[];stream=open(r/'facade-adapted.bin','wb')
for x in items:
 xf=np.array(x['world_transform_inches']);v=(z['v'+str(x['geometry_index'])]@xf[:3,:3].T+xf[:3,3])*25.4;v[:,:2]=v[:,:2]@R.T+t;f=z['f'+str(x['geometry_index'])];c=(v.min(0)+v.max(0))/2;zone='Dormitory' if 80000<c[0]<101200 and 87500<c[1]<104000 else 'Teaching';lo=v[:,2].min();hi=v[:,2].max();pre=[lo,hi]
 # Horizontal bands keep their section height, relocate their top with the floor mapping.
 # Tall components preserve topology while following independent floor elevations.
 if hi-lo<=950:
  newtop=zmap(np.array([hi]),zone)[0];v[:,2]+=newtop-hi;method='relocate_keep_section'
 else:v[:,2]=zmap(v[:,2],zone);method='piecewise_floor_map'
 origin=v.min(0);local=np.round(v-origin,4);key=hashlib.sha256(local.tobytes()+f.tobytes()).hexdigest()
 if key not in hashes:
  k=len(geos);hashes[key]=k;off=stream.tell();stream.write(local.astype('<f8').tobytes());stream.write(f.astype('<i4').tobytes());geos.append({'offset':off,'vertices':len(v),'triangles':len(f),'hash':key})
 color=(x.get('material') or {}).get('color',[235,235,230]);floor=int(np.clip(np.searchsorted(levels[zone][1],float(v[:,2].mean()),side='right'),1,7));floorname=str(floor)+'F' if floor<7 else 'RF';instances.append({'geometry_index':hashes[key],'origin_mm':origin.tolist(),'bbox_mm':[v.min(0).tolist(),v.max(0).tolist()],'source_index':x['index'],'source_path':x['path'],'source_definition':x['definition'],'source_material':x.get('material'),'zone':zone,'floor':floorname,'color':color,'z_method':method,'source_z_range_mm':pre,'target_z_range_mm':[float(v[:,2].min()),float(v[:,2].max())]})
stream.close();data={'geometries':geos,'instances':instances,'registration':reg,'level_maps':levels,'z_note':'Horizontal sections<=950mm keep thickness; tall components piecewise follow floor heights. Above roof preserve relative height. Source 1F determined from major horizontal finished surfaces; review evidence in su-elevations.json.'};json.dump(data,open(r/'facade-adapted.json','w',encoding='utf-8'),ensure_ascii=False,indent=2);print(json.dumps({'instances':len(instances),'definitions':len(geos),'zones':dict(Counter(x['zone'] for x in instances)),'floor_maps':levels}))
