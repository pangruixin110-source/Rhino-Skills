from pathlib import Path
import importlib.util,json,math
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from shapely import set_precision
W=Path(__file__).resolve().parent
P=json.load(open(W/'all-processed.json'))
sp=importlib.util.spec_from_file_location('stages','/.codex/skills/rhino-planar-solids/scripts/plan_stages.py');st=importlib.util.module_from_spec(sp);sp.loader.exec_module(st)
# Reuse only the proven axis extraction functions; no execution of previous task.
src=Path('.//artifacts/south-update-20261125/plan_new.py').read_text();start=src.index('def axis(poly):');end=src.index('out={};summary=');ns={}
import numpy as np
ns.update({'np':np,'LineString':LineString,'Polygon':Polygon});exec(src[start:end],ns)
def polys(g):
 if g.is_empty:return[]
 if g.geom_type=='Polygon':return[g]
 return[p for q in getattr(g,'geoms',[])for p in polys(q)]
def ser(p):return{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
def shape(p):return Polygon(p['outer'],p['holes'])
raw=json.load(open(W.parent/'south-cad-20261208/wall-candidate/new-plan.json'))
plans={};summary=[];head_audit={}
def door_head_strips(floor, door):
    bridges=[]
    attempted=0
    verified=0
    for axis, rec in zip(raw[floor]['doors'],raw[floor]['door_depths']):
        a,b=map(np.array,axis)
        u=(b-a)/np.linalg.norm(b-a)
        n=np.array([-u[1],u[0]])
        sides=rec['jambs']
        if len(sides)!=2:
            continue
        attempted+=1
        _,_,left_lo,left_hi=sides[0]
        _,_,right_lo,right_hi=sides[1]
        p=Polygon([a+n*left_lo,b+n*right_lo,b+n*right_hi,a+n*left_hi])
        if not p.is_valid or p.area<=0 or p.intersection(door).area/p.area<.7:
            continue
        bridges.append(p)
        verified+=1
    head_audit[floor]={'candidate_door_axes':len(raw[floor]['doors']),'two_side_matches':attempted,'head_strips':verified}
    return set_precision(unary_union(bridges),.000001)
for floor,p in P.items():
 gs={role:set_precision(unary_union([shape(q)for q in rr]),.000001)for role,rr in p['regions'].items()};bridge=door_head_strips(floor,gs['door']);head_full=unary_union([gs['wall'],gs['window'],bridge,gs['door'].difference(bridge.buffer(100))]);full=unary_union([*gs.values(),head_full]);base=p['z'];top=p['wall_top']-base;sill=p['window_sill']-base;head=p['window_head']-base
 cuts=sorted(set([0,sill,2200,head,top]));levels=[]
 for lo,hi in zip(cuts,cuts[1:]):
  material=head_full if lo>=2200 else full.difference(gs['door'])
  if lo>=sill and lo<head:material=material.difference(gs['window'])
  levels.append((lo,hi,set_precision(material,.000001)))
 components=[]
 for i,c in enumerate(polys(full)):
  if c.area<.000001:continue
  bands=[{'z0':lo,'z1':hi,'polygons':[ser(q)for q in polys(set_precision(g.intersection(c),.000001))if q.area>1e-8]}for lo,hi,g in levels]
  component=st.plan_stages(bands);ox,oy=c.bounds[:2]
  for lv in component['levels']+component['caps']:
   for q in lv['polygons']:
    q['outer']=[[x-ox,y-oy]for x,y in q['outer']];q['holes']=[[[x-ox,y-oy]for x,y in h]for h in q['holes']]
  arcs=[dict(a,center=[a['center'][0]-ox,a['center'][1]-oy],ends=[[x-ox,y-oy]for x,y in a['ends']])for a in p['arcs']if Point(a['center']).distance(c)<a['radius']+2]
  components.append({'index':i,'origin':[ox,oy,base],'component':component,'arcs':arcs})
 windowaxes=[];window_fallbacks=[]
 for wi,q in enumerate(polys(gs['window'])):
  axes=ns['window_axes'](q)
  if not axes:
   rect=q.minimum_rotated_rectangle;delta=q.symmetric_difference(rect).area/max(q.area,1e-12)
   if delta<=.05:
    axes=[ns['axis'](q)];window_fallbacks.append({'region':wi,'rectangle_fit_relative_area':delta})
   else:window_fallbacks.append({'region':wi,'unresolved_nonrectangular':delta})
  windowaxes.extend(list(l.coords)for l in axes)
 dooraxes=[list(ns['axis'](q).coords)for q in polys(gs['door'])]
 plans[floor]={'z':base,'height':p['height'],'wall_top':p['wall_top'],'window_sill':p['window_sill'],'window_head':p['window_head'],'components':components,'window_axes':windowaxes,'window_axis_fits':window_fallbacks,'doors':dooraxes,'window_regions':[ser(q)for q in polys(gs['window'])],'door_opening_regions':[ser(q)for q in polys(gs['door'])],'full_material':[ser(q)for q in polys(full)]}
 row={'floor':floor,'wall_components':len(components),'window_spans':len(windowaxes),'door_spans':len(dooraxes),'base':base,'wall_top':p['wall_top'],'arcs':len(p['arcs'])};summary.append(row);print(row,flush=True)
 (W/'solid-plan-progress.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
(W/'solid-plan.json').write_text(json.dumps(plans,ensure_ascii=False));(W/'solid-plan-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))

(W/'head-audit.json').write_text(json.dumps(head_audit,indent=2))
