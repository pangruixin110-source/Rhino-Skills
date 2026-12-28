import json,math
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union,polygonize
from shapely import make_valid,set_precision
W=Path(__file__).parent;groups=json.loads((W/'window-groups.json').read_text());summary=[]
for f,gs in groups.items():
 src=json.loads((W/(f+'-source.json')).read_text());replacement=[];large=[]
 for g in gs:
  a,b=g['bbox'];width=b[0]-a[0];height=b[1]-a[1]
  if min(width,height)<600:replacement.append({'role':'window','closed':True,'points':[[a[0],a[1]],[b[0],a[1]],[b[0],b[1]],[a[0],b[1]],[a[0],a[1]]],'source':g['definition']});continue
  cs=[LineString(c['points']) for c in g['curves'] if len(c['points'])>1];regions=list(polygonize(unary_union([set_precision(c,.05) for c in cs])));thin=[q for q in regions if 100<q.area<5e7 and q.buffer(-250).is_empty]
  if not thin:raise ValueError('Cannot resolve compound window '+f+' '+g['definition'])
  for q in thin:
   # Real narrow region may bend. Split its ring into straight narrow bands using source regions where possible.
   if q.interiors:
    # Use edge bands clipped against ring, preserving curved return pieces.
    for a,b in zip(q.exterior.coords,list(q.exterior.coords)[1:]):
     band=LineString([a,b]).buffer(250,cap_style='flat').intersection(q)
     for p in ([band] if band.geom_type=='Polygon' else getattr(band,'geoms',[])):
      if p.geom_type=='Polygon' and p.area>100:replacement.append({'role':'window','closed':True,'points':list(p.exterior.coords),'source':g['definition']})
   else:replacement.append({'role':'window','closed':True,'points':list(q.exterior.coords),'source':g['definition']})
  large.append({'definition':g['definition'],'bbox':[width,height],'regions':len(regions),'thin':len(thin)})
 src['items']=[q for q in src['items'] if q['role']!='window']+replacement
 (W/(f+'-source.json')).write_text(json.dumps(src,ensure_ascii=False));summary.append({'floor':f,'blocks':len(gs),'window_regions':len(replacement),'compound':large})
(W/'window-refinement.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))
