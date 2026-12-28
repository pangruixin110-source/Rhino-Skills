import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
old=Path('artifacts/south-multifloor-20261105');r=Path('artifacts/south-newcad-20261105');out={};summ=[]
def full(p):return unary_union([Polygon(x['outer'],x['holes']) for c in p['components'] for x in c['levels'][-1]['polygons']])
for f in ['3F','4F','5F','6F']:
 p=json.load(open(r/(f+'-plan.json')));o=json.load(open(old/(f+'-plan.json')));of=full(o);nf=full(p);delta=nf.difference(of.buffer(.1));inds=[];oldinter=[]
 for i,c in enumerate(p['components']):
  g=unary_union([Polygon(x['outer'],x['holes']) for x in c['levels'][-1]['polygons']])
  if g.intersection(delta).area>100:
   inds.append(i);oldinter.append({'component':i,'old_overlap_m2':g.intersection(of).area/1e6,'bounds':g.bounds})
 oldwin=unary_union([Polygon(x['outer'],x['holes']) for x in o['windows']]);newwins=[x for x in p['windows'] if Polygon(x['outer'],x['holes']).difference(oldwin.buffer(.5)).area>Polygon(x['outer'],x['holes']).area*.8]
 olddoors=unary_union([LineString(x) for x in o['doors']]);newdoors=[x for x in p['doors'] if LineString(x).difference(olddoors.buffer(1)).length>LineString(x).length*.8]
 oldrail=unary_union([LineString(x) for x in o['railing']]);newrail=unary_union([LineString(x) for x in p['railing']]);diff=newrail.difference(oldrail.buffer(.1));lines=[diff] if diff.geom_type=='LineString' else list(diff.geoms);ra=[list(x.coords) for x in lines if x.geom_type=='LineString' and x.length>10]
 out[f]={'component_indices':inds,'windows':newwins,'doors':newdoors,'railing':ra,'wall_overlap':oldinter};summ.append({'floor':f,'components':len(inds),'windows':len(newwins),'doors':len(newdoors),'railing_segments':len(ra),'overlap':oldinter})
json.dump(out,open(r/'dorm-delta.json','w'),indent=2);print(json.dumps(summ,ensure_ascii=False,indent=2))
