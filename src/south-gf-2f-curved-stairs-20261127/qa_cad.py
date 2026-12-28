from pathlib import Path
import json,numpy as np
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).resolve().parent;J=json.loads((W/'final-report.json').read_text());F=json.loads((W/'actual-faces.json').read_text());C=json.loads((W/'cad-plans.json').read_text());B=json.loads((W/'baseline-top-loops.json').read_text());dx=.04299509665

fine=json.loads((W/'cad-fine-world.json').read_text())
def cp(fi,i,d=0):
 r=next(r for r in fine if r['frame']==fi and r['index']==i);return Polygon(r['points'])
def oldhole(b,i):return Polygon([p[:2]for p in B[b]['loops'][i]['points']])
def actual_poly(row):return Polygon(next(r['points']for r in row['loops']if r['type']=='Outer'),[r['points']for r in row['loops']if r['type']=='Inner'])
opening=json.loads((W/'BG01-opening-plan.json').read_text());bg=unary_union([Polygon(p['outer'])for p in opening['polygons']]);expected={
 'GF-low':cp(0,278).difference(unary_union([oldhole(0,i)for i in range(1,6)])),
 'GF-raised':cp(0,279).difference(bg),
 '1F-':cp(2,294).difference(unary_union([cp(2,292)]+[oldhole(1,i)for i in range(2,13)])),
 '2F-low':cp(1,287,dx).difference(unary_union([cp(1,i,dx)for i in[282,283,284,285,290]]+[oldhole(2,i)for i in[5,6,7]])),
 '2F-field':cp(1,286,dx)}
slabs=[];faces_by_id={}
for row in F:faces_by_id.setdefault(row['id'],[]).append(row)
for r in J['added']:
 if r['role']!='slab_solid_120':continue
 rr=faces_by_id[r['id']];top=max(t['z']for t in rr);actual=unary_union([actual_poly(t)for t in rr if abs(t['z']-top)<.001]);label=next(k for k in expected if r['name'].startswith(k));ex=expected[label];diff=actual.symmetric_difference(ex).area;dist=actual.boundary.hausdorff_distance(ex.boundary);assert dist<.06,(label,dist);assert diff<max(1,ex.length*.06),(label,diff);slabs.append({'key':label,'area':actual.area,'CAD_area':ex.area,'area_difference_mm2':diff,'boundary_max_mm':dist,'top':top,'thickness':120})
# Saved actual control tread/landing boundary nets against currentCAD; noses intentionally separate.
plans=json.loads((W/'stairs-plan.json').read_text());nets=[]
for key,fi,indices in [('GF',4,None),('garden-1F',3,None),('grand-3F',6,None),('curved-2F',5,set(range(135,176)))]:
 rows=[r for r in F if(r['role']=='stair_body'and(key=='GF'and r['key'].startswith('GF')or r['key']==key))or(r['role']=='stair_solid'and r['key']==key and r['z']>0)]
 actual=unary_union([LineString(l['points'])for r in rows for l in r['loops']]);raw=[dict(r)for r in fine if r['frame']==fi and r['layer']=='建-墙-砖'and(indices is None or r['index']in indices)];tail=0
 if key=='GF':
  cap=next(r for r in raw if r['index']==52);edge=next(r for r in raw if r['index']==43);tail=__import__('math').dist(cap['points'][-1],edge['points'][0]);assert tail<1;cap['points']=cap['points'][:-1]+[edge['points'][0]]
 cad=unary_union([LineString(r['points'])for r in raw]);dist=actual.hausdorff_distance(cad);missing=cad.difference(actual.buffer(.05)).length;extra=actual.difference(cad.buffer(.05)).length;assert missing<.1 and extra<.1,(key,dist,missing,extra);nets.append({'key':key,'source_unbounded_tail_trimmed_mm':tail,'max_distance_mm':dist,'missing_length_above_0.05mm':missing,'extra_length_above_0.05mm':extra})
 fig,ax=plt.subplots(figsize=(13,8))
 def plot(g,color):
  if g.geom_type in['LineString','LinearRing']:ax.plot(*g.xy,c=color,lw=.7)
  else:
   for x in getattr(g,'geoms',[]):plot(x,color)
 plot(cad,'black');plot(actual,'red');ax.set_aspect('equal');ax.set_title(key+' actual control / CAD');fig.savefig(W/(key+'-CAD-overlay.png'),dpi=140);plt.close(fig)
# Native skin top/bottom actualZ must be10mm apart; base/nose geometry inspected separately.
finish=[]
for r in J['added']:
 if r['role']!='stair_tread_finish':continue
 rr=faces_by_id[r['id']];lo=min(x['z']for x in rr);hi=max(x['z']for x in rr);assert abs(hi-lo-10)<.001;finish.append({'id':r['id'],'base':lo,'top':hi})
qa={'passed':True,'slabs':slabs,'actual_control_nets':nets,'finish_solids_10mm':len(finish),'case':'GF1400; GFbig450/900, small150/300 exceptlast500/200; 3Fsmall150/300 terminal350, big450/900 stage6350; curvedCAD270 and1800landing; approvedBG01opening'};(W/'cad-qa.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2));print(qa)
