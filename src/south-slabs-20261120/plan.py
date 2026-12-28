import json,collections
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.validation import make_valid
def valid(p):
 q=make_valid(p)if not p.is_valid else p
 return unary_union([g for g in q.geoms if g.geom_type in ['Polygon','MultiPolygon']])if q.geom_type=='GeometryCollection'else q
w=Path(__file__).resolve().parent;j=json.loads((w/'inspection.json').read_text());rows=json.loads((w/'boundary-records.json').read_text());samples={r['id']:r for r in json.loads((w/'boundary-samples.json').read_text())};frames=[]
for f in j['cad_objects']:
 if f['layer']!='建-图框':continue
 x0,y0,_=f['bbox'][0];x1,y1,_=f['bbox'][1];texts={r['text']for r in j['cad_objects']if 'text'in r and x0<r['bbox'][0][0]<x1 and y0<r['bbox'][0][1]<y1};assert len(texts)==1;text=next(iter(texts));frames.append({'floor':text,'source_frame':f['id'],'offset':[-x0,-y0],'size':[x1-x0,y1-y0],'curves':[]})
for r in rows:
 if not r['kind'].startswith('cad'):continue
 x=sum(q[0]for q in r['bbox'])/2;y=sum(q[1]for q in r['bbox'])/2
 hits=[f for f in frames if 0<x+f['offset'][0]<f['size'][0]and 0<y+f['offset'][1]<f['size'][1]];assert len(hits)==1;r['floor']=hits[0]['floor'];hits[0]['curves'].append(r['id'])
polys={}
for f in frames:
 ps=[]
 for sid in f['curves']:
  p=Polygon([(x+f['offset'][0],y+f['offset'][1])for x,y in samples[sid]['points']]);ps.append(valid(p))
 reg=Polygon()
 for p in sorted(ps,key=lambda p:-p.area):reg=reg.symmetric_difference(p)
 polys[f['floor']]=reg;f['area_m2']=reg.area/1e6
 old=Polygon();parts=[]
 for s in j['slabs']:
  if s['users']['AIFloor']!=f['floor']or s['users']['AIRole']!='slab_finish_200' or s['users'].get('LocalDrop'):continue
  loops=[valid(Polygon(samples[r['id']]['points']))for r in rows if r['kind']=='old-border'and r['source']==s['id']];loops.sort(key=lambda p:-p.area);g=loops[0]
  for hole in loops[1:]:g=g.difference(hole)
  parts.append(g)
 old=unary_union(parts);f['old_area_m2']=old.area/1e6;f['new_minus_old_m2']=reg.difference(old).area/1e6;f['old_minus_new_m2']=old.difference(reg).area/1e6
print(json.dumps(frames,ensure_ascii=False,indent=2));(w/'frame-plan.json').write_text(json.dumps(frames,ensure_ascii=False,indent=2));(w/'boundary-records.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,axes=plt.subplots(3,3,figsize=(14,12))
for f,ax in zip(frames,axes.flat):
 for r in rows:
  if r.get('floor')!=f['floor']:continue
  if r['kind'].startswith('cad'):p=[(x+f['offset'][0],y+f['offset'][1])for x,y in samples[r['id']]['points']];color='tab:blue';alpha=.8
  elif r.get('role')=='slab_finish_200'and r.get('drop')=='0':p=samples[r['id']]['points'];color='tab:red';alpha=.6
  else:continue
  ax.plot(*zip(*p),color=color,linewidth=.5,alpha=alpha)
 ax.set_title(f['floor']);ax.set_aspect('equal');ax.axis('off')
fig.tight_layout();fig.savefig(w/'boundary-comparison.png',dpi=150)
