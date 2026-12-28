import json,collections,re,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
w=Path(__file__).resolve().parent;j=json.loads((w/'cad-slim.json').read_text());p=json.load(open(w.parent/'south-fourth-correction-20261117/final-plan.json'));frames=sorted(j['frames'],key=lambda r:r['bbox'][0][1],reverse=True);floor_order=['6F','5F','4F','3F','2F','1F','GF','B1'];names=['B1','GF','1F','2F','3F','4F','5F','6F'];trees={}
for fl in names:
 zone=next(z for z in p[fl]['zones']if z['zone']=='Teaching');ps=[v for c in zone['walls']for q in c['levels'][-1]['polygons']for ring in [q['outer']]+q.get('holes',[])for v in ring];trees[fl]=cKDTree(ps)
rows=[]
for i,frame in enumerate(frames):
 a,b=frame['bbox'];rr=[r for r in j['leaves']if a[0]-.1<=(r['bbox'][0][0]+r['bbox'][1][0])/2<=b[0]+.1 and a[1]-.1<=(r['bbox'][0][1]+r['bbox'][1][1])/2<=b[1]+.1];pts=[]
 for r in rr:
  if r['layer']=='建-墙-砖'and r.get('length',0)>.1:pts.extend([[v[0]-a[0],v[1]-a[1]]for v in [r['points'][0],r['points'][-1]]])
 pts=np.array(pts);scores={fl:round(float((tree.query(pts)[0]<1).mean()),4)for fl,tree in trees.items()};best=max(scores,key=scores.get);rows.append({'index':i,'floor':best,'expected_order':floor_order[i],'origin':a[:2],'bbox':frame['bbox'],'source_frame':frame['id'],'scores':scores,'counts':dict(collections.Counter(r['layer']for r in rr))})
assert len({r['floor']for r in rows})==8,[(r['index'],r['floor'])for r in rows]
(w/'frame-map.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));print(json.dumps([{'index':r['index'],'floor':r['floor'],'scores':r['scores'],'counts':r['counts']}for r in rows],ensure_ascii=False,indent=2))
