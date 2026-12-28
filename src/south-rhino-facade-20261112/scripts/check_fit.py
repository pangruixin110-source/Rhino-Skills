import json,numpy as np,ast,heapq,csv
from pathlib import Path
from collections import Counter
r=Path('.//artifacts/south-rhino-facade-20261112');src=r.parent/'south-skp-analysis-20261112';world={'main':[]};meta=json.load(open(r/'target-meshes.json'));raw=(r/'target-geometry.bin').read_bytes()
for x in meta:
 o=x['offset'];v=np.frombuffer(raw,dtype='<f8',count=x['vertices']*3,offset=o).reshape(-1,3);f=np.frombuffer(raw,dtype='<i4',count=x['triangles']*3,offset=o+x['vertices']*24).reshape(-1,3);world['main'].append((v,f))
mb=np.array([[v.min(0),v.max(0)] for v,f in world['main']]);cent=mb.mean(1);nodes=[];tree=ast.parse((src/'scripts/analyze.py').read_text());functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['build','bboxdist2','trinearest','closest']];exec(compile(ast.Module(body=functions,type_ignores=[]),'<checked-distance-functions>','exec'));build(np.arange(len(mb)));data=json.load(open(r/'facade-adapted.json'));raw=(r/'facade-adapted.bin').read_bytes();records=[]
for i,x in enumerate(data['instances']):
 g=data['geometries'][x['geometry_index']];o=g['offset'];v=np.frombuffer(raw,dtype='<f8',count=g['vertices']*3,offset=o).reshape(-1,3)+x['origin_mm'];f=np.frombuffer(raw,dtype='<i4',count=g['triangles']*3,offset=o+g['vertices']*24).reshape(-1,3);p=np.unique(np.round(v,4),axis=0);p=p[np.linspace(0,len(p)-1,min(8,len(p)),dtype=int)];samples=[(closest(pp),pp) for pp in p]
 if min(x[0][0] for x in samples)>200:
  extra=v[f].mean(1);extra=extra[np.linspace(0,len(extra)-1,min(30,len(extra)),dtype=int)];samples.extend((closest(pp),pp) for pp in extra)
 best,pp=min(samples,key=lambda q:q[0][0]);dist,k,q,fi=best;records.append({'source_index':x['source_index'],'zone':x['zone'],'floor':x['floor'],'sample_min_mm':dist,'samples':len(samples),'target_id':meta[k]['id'],'target_role':meta[k]['role'],'point':pp.tolist(),'closest':q.tolist()})
 if i%200==0:print(i,flush=True)
json.dump(records,open(r/'fit-check.json','w'),indent=2);print(Counter('<=50mm' if x['sample_min_mm']<=50 else '<=200mm' if x['sample_min_mm']<=200 else '<=1000mm' if x['sample_min_mm']<=1000 else '>1000mm' for x in records));print('largest',sorted(records,key=lambda x:-x['sample_min_mm'])[:3])
with open(r/'立面适配构件对应表.csv','w',encoding='utf-8-sig',newline='') as s:
 w=csv.writer(s);w.writerow(['源SU索引','栋','层','目标最近构件GUID','角色','最小采样距离_mm','采样数','说明'])
 for x in records:w.writerow([x['source_index'],x['zone'],x['floor'],x['target_id'],x['target_role'],x['sample_min_mm'],x['samples'],'有限表面采样；主体网格近似；不代表完整净距/连接验收'])
