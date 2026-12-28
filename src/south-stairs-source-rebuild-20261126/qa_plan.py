from pathlib import Path
import json,numpy as np
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from shapely import set_precision
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).resolve().parent;R=W.parent/'south-2f-raised-playground-20261126';rows=json.loads((W/'actual-faces.json').read_text());J=json.loads((W/'plans.json').read_text());report={'finish':[],'base':{}};maxerr=0
for r in J['finish']:
 a=[q for q in rows if q['role']=='stair_tread_finish'and q['key']==r['assembly']and int(q['cell'])==r['cell']];assert len(a)==2;top=max(a,key=lambda q:q['z']);bottom=min(a,key=lambda q:q['z']);assert abs(top['z']-r['base_z']-10)<.001 and abs(bottom['z']-r['base_z'])<.001
 actual=Polygon(top['loops'][0]['points']);expected=Polygon(r['outer']);err=actual.symmetric_difference(expected).area;assert err<.2 and actual.hausdorff_distance(expected)<.001;maxerr=max(maxerr,err);report['finish'].append({'assembly':r['assembly'],'cell':r['cell'],'thickness':top['z']-bottom['z'],'nose_edges':len(r['nose_edges']),'area_error_mm2':err})
C=json.loads((R/'connection-plans.json').read_text());B=J['grand']['basis'];o=np.array(B['O']);u=np.array(B['U']);v=np.array(B['V']);dx=J['dx'];GR=json.loads((R/'grand-regions.json').read_text())['regions']
for key in ['south','middle','north','long','grand']:
 actual=unary_union([Polygon(q['loops'][0]['points'])for q in rows if q['key']==key and q['role']=='stair_body'])
 if key=='grand':expected=unary_union([Polygon([o+u*x+v*y+[dx,0]for x,y in r['outer']])for r in GR])
 else:expected=unary_union([Polygon([[x+dx,y]for x,y in r['polygon']])for r in C[key]['cells']])
 delta=actual.symmetric_difference(expected).area;haus=set_precision(actual,.0001).hausdorff_distance(set_precision(expected,.0001));assert haus<.05 and delta<40,(key,delta,haus);report['base'][key]={'area_delta_mm2':delta,'exterior_distance_mm':haus}
 if key in ['long','grand']:
  fig,ax=plt.subplots(figsize=(15,10))
  def lines(g):return[g]if g.geom_type in ['LineString','LinearRing']else[q for a in getattr(g,'geoms',[])for q in lines(a)]
  for q in rows:
   if q['key']!=key:continue
   if q['role']=='stair_body':
    for l in q['loops']:
     p=np.array(l['points']);ax.plot(*p.T,c='black',lw=.75)
   if q['role']=='stair_tread_finish'and abs(q['z']-max(r['top_z']for r in J['finish']if r['assembly']==key and str(r['cell'])==q['cell']))<.001:
    for l in q['loops']:
     p=np.array(l['points']);ax.plot(*p.T,c='red',lw=.6)
  ax.set_aspect('equal');ax.set_title(key+' CAD control edges black / +10mm nose red');fig.savefig(W/(key+'-nose-overlay.png'),dpi=130)
report['passed']=True;report['max_finish_area_error_mm2']=maxerr;(W/'geometry-qa.json').write_text(json.dumps(report,indent=2));print({'base':report['base'],'finish_count':len(report['finish']),'max_finish_area_error_mm2':maxerr})
