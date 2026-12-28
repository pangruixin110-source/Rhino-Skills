import json,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import make_valid,set_precision
W=Path(__file__).parent;ZONE=box(80000,87500,101200,104000);FRAME=box(0,0,168200,118800)
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for x in getattr(g,'geoms',[]) for p in polys(x)]
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords) for h in p.interiors]}
def geo(rows):return unary_union([make_valid(Polygon(q['outer'],q.get('holes',[]))) for q in rows])
plans={f:json.loads((W/(f+'-plan.json')).read_text()) for f in ['B1','GF','1F','2F','3F','4F','5F','6F','RF']};sources={f:json.loads((W/(f+'-source.json')).read_text()) for f in plans};out={};summary=[]
for f,p in plans.items():
 floor={'z':p['z'],'height':p['height'],'zones':[]}
 for zn,region,z,h,source in [('Teaching',FRAME.difference(ZONE) if f in ['3F','4F','5F','6F','RF'] else FRAME,p['z'],p['height'],f)]+([] if f in ['B1','GF','1F','2F'] else [('Dormitory',ZONE,p['z'],3600 if f!='RF' else 0,'5F' if f=='6F' else f)]):
  pp=plans[source];ss=sources[source];sliding=[]
  for j,group in enumerate(ss['door_groups']):
   if any('arc' in c for c in group['curves']):continue
   leaves=[make_valid(Polygon(c['points'])) for c in group['curves'] if c['closed'] and len(c['points'])>=4]
   for leaf in leaves:
    if leaf.geom_type!='Polygon' or not region.covers(leaf):continue
    rect=leaf.minimum_rotated_rectangle;cs=list(rect.exterior.coords);edges=[LineString([a,b]) for a,b in zip(cs,cs[1:])];long=max(e.length for e in edges);short=min(e.length for e in edges)
    if not (500<long<3000 and 10<=short<=150):continue
    idx=min(range(4),key=lambda i:edges[i].length);a=edges[idx].interpolate(.5,normalized=True);b=edges[(idx+2)%4].interpolate(.5,normalized=True);axis=LineString([a,b]);sliding.append({'leaf':ser(leaf),'axis':list(axis.coords),'source':group['source'],'group':j})
  normal=[LineString(q) for q in pp['doors'] if region.covers(LineString(q))]
  normal=[l for l in normal if not any(Polygon(d['leaf']['outer']).buffer(250).intersects(l) for d in sliding)]
  # Collapse duplicate CAD door spans.
  seen=set();doors=[]
  for l in normal:
   key=tuple(sorted(tuple(round(x,2) for x in q) for q in [l.coords[0],l.coords[-1]]))
   if key not in seen:doors.append(list(l.coords));seen.add(key)
  windows=[ser(q) for q in polys(geo(pp['windows']).intersection(region)) if q.area>100] # openings use union, panels below retain source symbols
  panels=[]
  for win in pp['windows']:
   q=Polygon(win['outer'],win['holes'])
   if region.covers(q):panels.append(win)
   elif q.intersection(region).area>100:panels.extend(ser(x) for x in polys(q.intersection(region)))
  full=unary_union([geo(c['levels'][-1]['polygons']) for c in pp['components']]).intersection(region)
  slidingcuts=unary_union([LineString(d['axis']).buffer(100,cap_style='flat') for d in sliding]);doorcuts=unary_union([LineString(d).buffer(100,cap_style='flat') for d in doors]+[slidingcuts]);win=geo(windows)
  full=set_precision(unary_union([full,slidingcuts]).intersection(region),.05)
  components=[]
  if h:
   top=h-300;sill=0 if (f=='1F' or (f=='3F' and zn=='Dormitory')) else 900;levels=([(0,sill,full.difference(doorcuts))] if sill else [])+[(sill,2200,full.difference(unary_union([doorcuts,win]))),(2200,top-650,full.difference(win)),(top-650,top,full)]
   for component in polys(full):
    if component.area<=10:continue
    levelsout=[]
    for a,b,g in levels:
     clipped=set_precision(g.intersection(component),.05)
     levelsout.append({'z0':a,'z1':b,'polygons':[ser(q) for q in polys(clipped) if q.area>.1]})
    components.append({'levels':levelsout})
  # Source 6F plate is explicit; use its contours even when standard wall/door/window comes from 5F.
  slab=(unary_union([set_precision(Polygon(q['outer'],q['holes']),.05) for q in p['slabs']]) if zn=='Teaching' else Polygon()) if f=='3F' else geo(p['slabs']).intersection(region)
  zrow={'zone':zn,'z':z,'height':h,'source_floor':source,'walls':components,'doors':doors,'sliding':sliding,'windows':panels,'slabs':[ser(q) for q in polys(slab) if q.area>100],'slab_area':slab.area,'window_sill':(0 if (f=='1F' or (f=='3F' and zn=='Dormitory')) else 900),'window_height':(h-950-(0 if (f=='1F' or (f=='3F' and zn=='Dormitory')) else 900)) if h else None}
  floor['zones'].append(zrow);summary.append({'floor':f,'zone':zn,'source':source,'z':z,'walls':len(components),'doors':len(doors),'sliding_leaves':len(sliding),'windows':len(panels),'slab_m2':slab.area/1e6,'slab_holes':sum(len(q.interiors) for q in polys(slab))})
 out[f]=floor
(W/'final-plan.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));(W/'final-plan-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))
