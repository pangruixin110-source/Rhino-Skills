import json,numpy as np
from pathlib import Path
from shapely.geometry import shape,Polygon,LineString,Point
from shapely.ops import unary_union
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');regions={(x['zone'],x['floor'],x['z']):shape(x['geometry']) for x in json.load(open(r/'allowed-regions.json'))};meta=json.load(open(r/'result-meshes.json'));raw=(r/'result-geometry.bin').read_bytes();results=[]
def clip(poly,z,above):
 if len(poly)<3:return []
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da=a[2]-z;db=b[2]-z;ina=da>=-1e-7 if above else da<=1e-7;inb=db>=-1e-7 if above else db<=1e-7
  if ina:out.append(a)
  if ina!=inb:out.append(a+(b-a)*da/(da-db))
 return out
for i,x in enumerate(meta):
 o=x['offset'];v=np.frombuffer(raw,dtype='<f8',count=x['vertices']*3,offset=o).reshape(-1,3);f=np.frombuffer(raw,dtype='<i4',count=x['triangles']*3,offset=o+x['vertices']*24).reshape(-1,3)
 for p in x['pieces']:
  P=regions[(x['zone'],p['floor'],p['slab_z'])];parts=[];points=[]
  for tri in v[f]:
   poly=clip(list(tri),p['zmin'],True);poly=clip(poly,p['zmax'],False)
   if len(poly)<3:continue
   points.extend(poly);part=Polygon(np.array(poly)[:,:2]);
   if part.area>1e-7:parts.append(part)
  if not points:continue
  pts=np.unique(np.round(np.array(points)[:,:2],5),axis=0);dist=max(Point(q).distance(P) for q in pts);F=unary_union(parts) if parts else LineString(pts);out=F.difference(P.buffer(.01));area=out.area;length=out.length
  results.append({'id':x['id'],'source_index':x['source_index'],'floor':p['floor'],'zone':x['zone'],'max_vertex_outward_mm':dist,'outside_area_beyond_0_01mm':area,'outside_length_beyond_0_01mm':length,'failed':bool(dist>.021 or area>.05)})
 if i%400==0:print(i,flush=True)
summary={'objects':len(meta),'region_checks':len(results),'invalid':sum(not x['valid'] for x in meta),'closed':sum(x['solid'] for x in meta),'open':sum(not x['solid'] for x in meta),'max_outward_mm':max(x['max_vertex_outward_mm'] for x in results),'max_outside_area_beyond_0_01mm':max(x['outside_area_beyond_0_01mm'] for x in results),'failed':[x for x in results if x['failed']]};json.dump(results,open(r/'footprint-checks.json','w'),indent=2);json.dump(summary,open(r/'footprint-summary.json','w'),indent=2);print(summary)
