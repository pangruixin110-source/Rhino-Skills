import json,numpy as np,ast,heapq
from pathlib import Path
r=Path('.//artifacts/south-rhino-facade-20261112');data=json.load(open(r/'facade-adapted.json'));raw=(r/'facade-adapted.bin').read_bytes();allgeo=[]
for x in data['instances']:
 g=data['geometries'][x['geometry_index']];o=g['offset'];v=np.frombuffer(raw,dtype='<f8',count=g['vertices']*3,offset=o).reshape(-1,3)+x['origin_mm'];f=np.frombuffer(raw,dtype='<i4',count=g['triangles']*3,offset=o+g['vertices']*24).reshape(-1,3);allgeo.append((v,f))
tree=ast.parse((r.parent/'south-skp-analysis-20261112/scripts/analyze.py').read_text());functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['build','bboxdist2','trinearest','closest']];exec(compile(ast.Module(body=functions,type_ignores=[]),'<checked-distance-functions>','exec'));out=[]
for idx,x in enumerate(data['instances']):
 if x['source_index'] not in [6,1676,1696,1705]:continue
 order=[i for i in range(len(allgeo)) if i!=idx];world={'main':[allgeo[i] for i in order]};mb=np.array([[v.min(0),v.max(0)] for v,f in world['main']]);cent=mb.mean(1);nodes=[];build(np.arange(len(mb)));v,f=allgeo[idx];points=np.vstack([v,v[f].mean(1)]);a=[]
 for p in points:
  d,k,q,fi=closest(p);a.append((d,k,p,q))
 d,k,p,q=min(a,key=lambda x:x[0]);out.append({'source_index':x['source_index'],'nearest_facade_source_index':data['instances'][order[k]]['source_index'],'sample_distance_mm':d,'point':p.tolist(),'closest':q.tolist()})
json.dump(out,open(r/'assembly-contact-check.json','w'),indent=2);print(out)
