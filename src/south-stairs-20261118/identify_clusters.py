import json,math
from pathlib import Path
from shapely.geometry import LineString
from shapely.strtree import STRtree
r=Path(__file__).resolve().parent;a=json.loads((r/'cad-flat.json').read_text());frames=sorted([x for x in a if x['layer']=='建-图框'],key=lambda x:-x['bbox'][1]);out=[]
for fi,f in enumerate(frames):
 b=f['bbox'];rows=[x for x in a if x['layer']=='建-楼梯' and x.get('points') and b[0]<=x['bbox'][0]<=b[2] and b[1]<=x['bbox'][1]<=b[3]];gs=[LineString([(p[0]-b[0],p[1]-b[1]) for p in x['points']]) for x in rows];parents=list(range(len(gs)))
 def root(i):
  while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
  return i
 tree=STRtree(gs)
 for i,g in enumerate(gs):
  for j in tree.query(g.buffer(450)):
   j=int(j)
   if i<j and g.distance(gs[j])<=450:parents[root(j)]=root(i)
 groups={}
 for i,g in enumerate(gs):groups.setdefault(root(i),[]).append(i)
 for ci,inds in enumerate(groups.values()):
  bb=[min(gs[i].bounds[0] for i in inds),min(gs[i].bounds[1] for i in inds),max(gs[i].bounds[2] for i in inds),max(gs[i].bounds[3] for i in inds)];out.append({'frame_index':fi,'floor':['RF','6F','5F','4F','3F','2F','1F','GF','B1'][fi],'cluster':ci,'bbox':bb,'source_ids':[rows[i]['id'] for i in inds],'curves':len(inds),'points':[list(gs[i].coords) for i in inds]})
(r/'stair-clusters-draft.json').write_text(json.dumps(out,ensure_ascii=False));print('candidate groups',len(out));print([(x['floor'],x['cluster'],x['curves'],[round(v) for v in x['bbox']]) for x in out])
