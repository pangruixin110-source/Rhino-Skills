import json,numpy as np
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).resolve().parent;A=json.loads((W/'actual-faces.json').read_text());C=json.loads((W/'cad-plans.json').read_text());J=json.loads((W/'connection-plans.json').read_text());dx=json.loads((W/'alignment.json').read_text())['dx'];results={}
def poly(r):
 outer=next(l['points']for l in r['loops']if l['type']=='Outer');holes=[l['points']for l in r['loops']if l['type']=='Inner'];return Polygon([p[:2]for p in outer],[[p[:2]for p in h]for h in holes])
def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for a in getattr(g,'geoms',[])for q in lines(a)]
for floor in ['2F','3F']:
 actual=[poly(r)for r in A if r['floor']==floor and r['role']=='landscape_stair_surface'];P=unary_union(actual);edges=unary_union([p.boundary for p in actual]);source=[]
 if floor=='2F':
  actual.extend(poly(r)for r in A if r['role']=='landscape_ramp'and min(p[2]for l in r['loops']for p in l['points'])>4799);P=unary_union(actual);edges=unary_union([p.boundary for p in actual])
  for r in C[1]['objects']:
   if r['layer']=='建-墙-砖':source.append(LineString([[x+dx,y]for x,y in r['points']]))
  expected=unary_union([Polygon([[x+dx,y]for x,y in c['polygon']])for key in ['south','middle','north','long']for c in J[key]['cells']]+[Polygon([p[:2]for p in J['ramp']['outer']])])
 else:
  for r in C[2]['objects']:
   if r['layer']=='建-墙-砖':source.append(LineString([[x+dx,y]for x,y in r['points']]))
  R=json.loads((W/'grand-regions.json').read_text());B=R['basis'];o=np.array(B['O']);u=np.array(B['U']);v=np.array(B['V']);expected=unary_union([Polygon([o+u*x+v*y+[dx,0]for x,y in r['outer']],[[o+u*x+v*y+[dx,0]for x,y in h]for h in r['holes']])for r in R['regions']])
 cad=unary_union(source);r={'footprint_symmetric_difference_mm2':P.symmetric_difference(expected).area,'CAD_line_network_hausdorff_mm':edges.hausdorff_distance(cad),'missing_cad_edges_length_mm':cad.difference(edges.buffer(.05)).length,'extra_edges_length_mm':edges.difference(cad.buffer(.05)).length,'overlap_area_mm2':sum(p.area for p in actual)-P.area};assert r['footprint_symmetric_difference_mm2']<.1 and r['missing_cad_edges_length_mm']<.1 and r['extra_edges_length_mm']<.1 and abs(r['overlap_area_mm2'])<.1 and r['CAD_line_network_hausdorff_mm']<.05,r;results[floor]=r
 fig,ax=plt.subplots(figsize=(13,11))
 for l in lines(edges):ax.plot(*l.xy,c='red',lw=1.8)
 for l in lines(cad):ax.plot(*l.xy,c='black',lw=.65)
 ax.set_aspect('equal');ax.set_title(floor+' actual Rhino red / CAD black');fig.savefig(W/(floor+'-actual-CAD-overlay.png'),dpi=130)
# Expected preserved three stair openings (including compound courtyard/stair opening) remain empty in new lower slab.
slabs=[poly(r)for r in A if r['role']=='slab_solid_120'and r['z']>4700];l=next(p for p in slabs if p.bounds[0]<30000);old=json.loads((W/'baseline-2F-faces.json').read_text())[0];voidchecks=[]
for i in [5,6,7]:
 hole=Polygon(old['loops'][i]['points']);intr=hole.intersection(l).area;assert intr<.1,(i,intr);voidchecks.append({'hole':i,'filled_area_mm2':intr})
# Ramp real top slope and extents from native tilted face.
ramp=next(r for r in A if r['role']=='landscape_ramp'and min(p[2]for l in r['loops']for p in l['points'])>4799);ps=[p for l in ramp['loops']for p in l['points']];assert abs(min(p[2]for p in ps)-4800)<.001 and abs(max(p[2]for p in ps)-5400)<.001;assert abs(abs(ramp['normal_z'])-1/(1+.1**2)**.5)<1e-8
results['preserved_voids']=voidchecks;results['ramp']={'slope':.1,'lower':4800,'upper':5400};results['passed']=True;(W/'cad-qa.json').write_text(json.dumps(results,indent=2));print(results)
