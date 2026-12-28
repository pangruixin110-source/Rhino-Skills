from pathlib import Path
import importlib.util,json,math,hashlib
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;ROOT=W.parent.parent;SRC=ROOT/'artifacts/south-update-20261125'
spec=importlib.util.spec_from_file_location('prep','/.codex/skills/rhino-cad-preprocess/scripts/preprocess_regions.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
P=json.load(open(SRC/'new-plan.json'));LOW=json.load(open(ROOT/'artifacts/south-lower-teaching-walls-20261126/new-plan.json'))
phase=[-.20812734,.77292689]
out={};summ=[]
for floor,plan in P.items():
 jobs=[plan]+([LOW[floor]]if floor in ['1F','2F']else[])
 def shape(p):return Polygon(p['outer'],p['holes'])
 raw={role:unary_union([shape(p)for job in jobs for p in job[key]])for role,key in [('wall','wall_material'),('window','window_regions'),('door','door_opening_regions')]}
 arcs=[]
 for job in jobs:
  for row in job['components']:
   for ar in row.get('arcs',[]):
    ar=dict(ar,center=[ar['center'][0]+row['origin'][0],ar['center'][1]+row['origin'][1]],ends=[[p[0]+row['origin'][0],p[1]+row['origin'][1]]for p in ar['ends']])
    if not any(math.dist(ar['center'],a['center'])<.001 and abs(ar['radius']-a['radius'])<.001 for a in arcs):arcs.append(ar)
 protected=[]
 if arcs:
  for g in raw.values():
   for p in prep.polys(g):
    for ring in [p.exterior,*p.interiors]:
     for xy in ring.coords:
      if any(abs(math.dist(xy,a['center'])-a['radius'])<.003 for a in arcs):protected.append(list(xy))
 result,qa,moves=prep.preprocess(raw,phase,protected_points=protected)
 def ser(g):return[{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}for p in prep.polys(g)]
 out[floor]={'regions':{role:ser(g)for role,g in result.items()},'audit':qa,'arcs':arcs,'z':plan['z'],'height':plan['height'],'wall_top':plan['wall_top'],'window_sill':plan['window_sill'],'window_head':plan['window_head'],'original_doors':plan['doors'],'original_window_axes':plan['window_axes']}
 (W/(floor+'-processed.json')).write_text(json.dumps(out[floor],ensure_ascii=False));(W/(floor+'-vertex-changes.json')).write_text(json.dumps(moves))
 summ.append({'floor':floor,'arcs':len(arcs),'protected_points':len(protected),**{k:qa[k]for k in ['moved_vertices','max_displacement_mm','statistics','components_before','components_after','correction_maxima']}})
 (W/'preprocess-progress.json').write_text(json.dumps(summ,ensure_ascii=False,indent=2));print(floor,qa['moved_vertices'],qa['max_displacement_mm'],qa['statistics'],flush=True)
(W/'all-processed.json').write_text(json.dumps(out,ensure_ascii=False));(W/'preprocess-summary.json').write_text(json.dumps(summ,ensure_ascii=False,indent=2))
