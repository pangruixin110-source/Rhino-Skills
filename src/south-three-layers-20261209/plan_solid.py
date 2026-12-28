from pathlib import Path
import importlib.util,json,math
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from shapely import set_precision
W=Path(__file__).resolve().parent
raw=json.load(open(W/'new-plan.json'))
P={fl:{
 'regions': {'wall':p['wall_material'],'window':p['window_regions'],'door':p['door_opening_regions']},
 'arcs':[dict(a,center=[a['center'][0]+q['origin'][0],a['center'][1]+q['origin'][1]],ends=[[x+q['origin'][0],y+q['origin'][1]] for x,y in a['ends']]) for q in p['components'] for a in q['arcs']],
 'z':p['z'],'height':p['height'],'wall_top':p['wall_top'],'window_sill':p['window_sill'],'window_head':p['window_head'],
 } for fl,p in raw.items()}
for f in P.values():
 f['arcs']=list({tuple(round(x,4) for x in [*a['center'],a['radius'],*a['ends'][0],*a['ends'][1]]):a for a in f['arcs']}.values())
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
 gs={role:set_precision(unary_union([shape(q)for q in rr]),.000001)for role,rr in p['regions'].items()};bridge=door_head_strips(floor,gs['door']);head_full=unary_union([gs['wall'],gs['window'],bridge,gs['door'].difference(bridge.buffer(.002))]);full=unary_union([*gs.values(),head_full]);base=p['z'];top=p['wall_top']-base;sill=p['window_sill']-base;head=p['window_head']-base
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
 used=[]
 for rec in raw[floor]['window_sources']:
  line=LineString(rec['axis'])
  remaining=line.intersection(gs['window']).difference(unary_union(used).buffer(1.0,cap_style='flat')) if used else line.intersection(gs['window'])
  for k in [remaining] if remaining.geom_type=='LineString' else getattr(remaining,'geoms',[]):
   if k.geom_type!='LineString' or k.length<50:continue
   endpoints=[k.coords[0],k.coords[-1]]
   windowaxes.append(endpoints);used.append(LineString(endpoints))
   window_fallbacks.append({'path':rec['path'],'axis':endpoints})
 dooraxes=[]
 for axis,depth in zip(raw[floor]['doors'],raw[floor]['door_depths']):
  a,b=map(np.array,axis);u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]])
  ds=depth['jambs'];dl=(ds[0][2]+ds[0][3])/2;dr=(ds[-1][2]+ds[-1][3])/2
  dooraxes.append([(a+n*dl).tolist(),(b+n*dr).tolist()])
 plans[floor]={'z':base,'height':p['height'],'wall_top':p['wall_top'],'window_sill':p['window_sill'],'window_head':p['window_head'],'components':components,'window_axes':windowaxes,'window_axis_fits':window_fallbacks,'doors':dooraxes,'window_regions':[ser(q)for q in polys(gs['window'])],'door_opening_regions':[ser(q)for q in polys(gs['door'])],'full_material':[ser(q)for q in polys(full)]}
 row={'floor':floor,'wall_components':len(components),'window_spans':len(windowaxes),'door_spans':len(dooraxes),'base':base,'wall_top':p['wall_top'],'arcs':len(p['arcs'])};summary.append(row);print(row,flush=True)
 (W/'solid-plan-progress.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
(W/'solid-plan.json').write_text(json.dumps(plans,ensure_ascii=False));(W/'solid-plan-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))

(W/'head-audit.json').write_text(json.dumps(head_audit,indent=2))
