import json,math,importlib.util
from pathlib import Path
from shapely.geometry import Polygon,GeometryCollection
from shapely.ops import unary_union
from shapely import make_valid,set_precision
from shapely.validation import explain_validity
W=Path.cwd()
V=json.loads((W/'vectors.json').read_text())
B=json.loads((W/'base-slabs.json').read_text())
def poly(g):
 if g.geom_type=='Polygon':
  if not g.is_empty:yield g
 elif hasattr(g,'geoms'):
  for p in g.geoms:yield from poly(p)
def sr(p):
 return dict(outer=list(p.exterior.coords),holes=[list(x.coords) for x in p.interiors],area=p.area)
picks=[
 ('B1',0,[], 'B1-楼板-slab_solid_120'),
 ('GF',1,[], 'GF-raised-120mm楼板-0'),
 ('1F',1,[0], '1F-120mm楼板-0'),
 ('2F',4,[0,1,2,5], '2F-low-120mm楼板-0'),
 ('3F',2,[0,3], '3F-共用楼板教学区余部'),
 ('4F',2,[0,1], '4F-楼板-slab_solid_120'),
 ('5F',2,[0,1], '5F-楼板-slab_solid_120'),
 ('6F',0,[1,3], '6F-楼板-slab_solid_120')]
output=[]
for fl,oi,hi,name in picks:
 cad=V['slab-'+fl];old=next(r for r in B if r['name']==name)
 shape=Polygon(cad[oi]['xy']); old_main=Polygon(next(g['xy'] for g in old['faces'][0] if g['type']=='Outer'))
 gap=math.dist(cad[oi]['xy'][0],cad[oi]['xy'][-1])
 repair=None
 if not shape.is_valid or gap>.001:
  valid=list(poly(make_valid(shape)))
  assert gap<.05 and len(valid)==1,(fl,gap,explain_validity(shape))
  repair=dict(gap_mm=gap,reason=explain_validity(shape))
  shape=valid[0]
 holes=[Polygon(cad[i]['xy']) for i in hi]
 for rr in old['faces'][0]:
  if rr['type']!='Inner':continue
  q=Polygon(rr['xy']);assert q.is_valid,(fl,explain_validity(q))
  if any(q.intersection(s).area/max(q.area,s.area)>.8 for s in holes):continue
  holes.append(q)
 if fl=='3F':
  dorm=next(r for r in B if r['name']=='3F-宿舍连续楼板-阳台降200')
  holes.extend(Polygon(gg['xy']) for face in dorm['faces'] for gg in face if gg['type']=='Outer')
 # Common vertices are adjusted on the merged material domain.
 raw=set_precision(shape.difference(unary_union(holes)),.001)
 audit={"grid_mm":.001,"moved_vertices":0}
 p=raw
 assert p.is_valid and abs(p.area-raw.area)<max(raw.area*.001,50000)
 old_area=old_main.area-sum(Polygon(t['xy']).area for t in old['faces'][0] if t['type']=='Inner')
 output.append(dict(floor=fl,z=round(old['bmax'][2],5),thickness=150,old_id=old['id'],
                    parts=[sr(x) for x in poly(p) if x.area>1],source_outer=cad[oi],source_holes=[cad[j] for j in hi],
                    audit=audit,repair=repair,old_area=old_area,new_area=p.area))
 print(fl,len(list(poly(p))),round(old_area/1e6),round(p.area/1e6),audit['moved_vertices'])
(W/'slab-plan.json').write_text(json.dumps(output,ensure_ascii=False))
