from pathlib import Path
import json,numpy as np,struct
r=Path('.//artifacts/south-skp-analysis-20261112');rels=json.load(open(r/'relationships.json'));rel={x['facade_path']:x for x in rels};allmeta={}
for label in ['facade','main']:
 z=np.load(r/(label+'-geometries.npz'));items=json.load(open(r/(label+'-meshes.json'),encoding='utf-8'))['instances'];geos={}
 with (r/(label+'-geometry.bin')).open('wb') as out:
  for k in sorted(int(x[1:]) for x in z.files if x.startswith('v')):
   v=np.asarray(z['v'+str(k)]*25.4,dtype='<f8');f=np.asarray(z['f'+str(k)],dtype='<i4');off=out.tell();out.write(v.tobytes());out.write(f.tobytes());geos[str(k)]={'offset':off,'vertices':len(v),'triangles':len(f)}
 clean=[]
 for x in items:
  y=dict(x);y['color_class']=rel[x['path']]['distance_category'] if label=='facade' else 'context';clean.append(y)
 (r/(label+'-review.json')).write_text(json.dumps({'geometries':geos,'instances':clean},ensure_ascii=False),encoding='utf-8')
print('review binary prepared')
