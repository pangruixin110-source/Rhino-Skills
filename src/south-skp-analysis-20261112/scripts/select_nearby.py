import numpy as np,json
from pathlib import Path
r=Path('.//artifacts/south-skp-analysis-20261112');f=json.load(open(r/'facade-inventory.json'))['rows'];m=json.load(open(r/'main-inventory.json'))['rows'];fs=[x for x in f if x['analysis_visible'] and x['direct_faces'] and x['bbox_mm']];ms=[x for x in m if x['analysis_visible'] and x['direct_faces'] and x['bbox_mm']];fb=np.array([x['bbox_mm'] for x in fs]);mb=np.array([x['bbox_mm'] for x in ms]);mind=np.full(len(ms),np.inf)
for k in range(0,len(fs),50):
 b=fb[k:k+50];gap=np.maximum(np.maximum(b[:,None,0]-mb[None,:,1],mb[None,:,0]-b[:,None,1]),0);dist=np.linalg.norm(gap,axis=2);mind=np.minimum(mind,dist.min(0))
selected=[x['path'] for x,d in zip(ms,mind) if d<=3000]
json.dump({'facade_paths':[x['path'] for x in fs],'main_paths':selected,'main_min_bbox_gap':{x['path']:float(d) for x,d in zip(ms,mind) if d<=3000},'filter_radius_mm':3000},open(r/'selection.json','w'));print({'facade_mesh_containers':len(fs),'main_selected':len(selected),'main_total_visible_direct_geometry':len(ms),'source_face_count_selected':sum(x['direct_faces'] for x,d in zip(ms,mind) if d<=3000)})
