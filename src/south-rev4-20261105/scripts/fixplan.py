import json
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,split
r=Path('artifacts/south-rev4-20261105');p=json.load(open(r/'update-plan.json'));out={'lintels':{},'slab3F':[]}
def polys(g):
 if g.is_empty:return[]
 if g.geom_type=='Polygon':return[g]
 return[p for q in getattr(g,'geoms',[]) for p in polys(q)]
def ser(q):return {'outer':list(q.exterior.coords),'holes':[list(h.coords) for h in q.interiors]}
for f,d in p['floors'].items():
 if not d['sliding']:continue
 source=json.load(open('artifacts/south-newcad-20261105/'+f+'-plan.json'));full=unary_union([Polygon(q['outer'],q['holes']) for c in source['components'] for q in c['levels'][-1]['polygons']]);out['lintels'][f]=[]
 for door in d['sliding']:
  a,b=door['baseline'];x=a[0]-.1;y=(a[1]+b[1])/2
  sect=full.intersection(LineString([(x,y-350),(x,y+350)]))
  if sect.is_empty:raise Exception('No adjacent wall')
  seg=min(list(sect.geoms) if hasattr(sect,'geoms') else [sect],key=lambda q:q.distance(Point(x,y)))
  lo,hi=seg.bounds[1],seg.bounds[3]
  q=Polygon([(a[0]-.1,lo),(b[0]+.1,lo),(b[0]+.1,hi),(a[0]-.1,hi)])
  if not 50<hi-lo<400:raise Exception('thickness')
  out['lintels'][f].append({'poly':ser(q),'source':door['source']})
# Cut along holes into simple bounded planar patches, then union the resulting solids.
for q in p['floors']['3F']['slab_rest']:
 g=Polygon(q['outer'],q['holes']);pieces=[g]
 for hole in list(g.interiors):
  y=Polygon(hole).representative_point().y;line=LineString([(-1000,y),(180000,y)])
  pieces=[a for x in pieces for a in polys(split(x,line))]
 out['slab3F'].extend(ser(x.simplify(.001,preserve_topology=True)) for x in pieces)
json.dump(out,open(r/'correction-plan.json','w'));print({f:len(x) for f,x in out['lintels'].items()},'slab pieces',len(out['slab3F']))
