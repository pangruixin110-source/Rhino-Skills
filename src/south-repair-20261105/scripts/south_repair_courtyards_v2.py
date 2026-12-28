import json
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import set_precision
old=Path('artifacts/south-multifloor-20261105');r=Path('artifacts/south-repair-20261105');d=json.load(open(r/'repair-plan.json'));out={}
for f in ['2F','5F']:
 p=json.load(open(old/(f+'-plan.json')));s=json.load(open(old/(f+'-source.json')));rails=[i for i in s['items'] if i['role']=='railing'];hole=next(Polygon(h) for q in p['slabs'] for h in q['holes'] if Polygon(h).centroid.y>75000)
 inds=[2,3] if f=='2F' else [1];void=unary_union([Polygon(rails[i]['points']) for i in inds]);patch=set_precision(hole,.05).difference(set_precision(void,.05))
 parts=[patch] if patch.geom_type=='Polygon' else [q for q in patch.geoms if q.geom_type=='Polygon'];ser=lambda q:{'outer':list(q.exterior.coords),'holes':[list(h.coords) for h in q.interiors]}
 out[f]={'patches':[ser(q) for q in parts if q.area>1],'base':d[f]['base'],'basis':'North courtyard source slab opening exceeds the actual inner closed railing boundary; add missing edge/connecting board while retaining actual courtyard void(s)','voids':[ser(q) for q in ([void] if void.geom_type=='Polygon' else void.geoms)]}
 previous=json.load(open(r/'courtyard-patches.json'))[f];d[f]['patches']=[q for q in d[f]['patches'] if q not in previous['patches']]+out[f]['patches'];d[f]['preserved_voids']=[q for q in d[f]['preserved_voids'] if q not in previous['voids']]+out[f]['voids'];print(f,'court edge addition',patch.area/1e6)
json.dump(d,open(r/'repair-plan.json','w'),ensure_ascii=False,indent=2);json.dump(out,open(r/'courtyard-patches.json','w'),ensure_ascii=False,indent=2)
