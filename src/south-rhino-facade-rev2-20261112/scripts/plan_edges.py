import json,numpy as np,math
from pathlib import Path
from collections import defaultdict,Counter
from shapely.geometry import Polygon,LineString,Point,box,mapping
from shapely.ops import unary_union,nearest_points
from shapely.affinity import translate
from shapely import make_valid
r=Path('.//artifacts/south-rhino-facade-rev2-20261112');src=r.parent/'south-rhino-facade-20261112';data=json.load(open(src/'facade-adapted.json'));rows=json.load(open(r/'slab-footprints.json'));groups=defaultdict(list);levels={};raw=(src/'facade-adapted.bin').read_bytes()
for x in rows:
 p=Polygon()
 for loop in x['loops']:
  ring=make_valid(Polygon(loop));p=p.symmetric_difference(ring)
 groups[(x['zone'],x['floor'],x['z'])].append(p)
P={k:unary_union(v) for k,v in groups.items()}
for zone in ['Teaching','Dormitory']:levels[zone]=sorted([(z,f) for zz,f,z in P if zz==zone])
json.dump([{'zone':k[0],'floor':k[1],'z':k[2],'geometry':mapping(p)} for k,p in P.items()],open(r/'allowed-regions.json','w'))
def rings(poly):
 if poly.geom_type=='Polygon':return [poly.exterior,*poly.interiors]
 return [ring for p in poly.geoms for ring in rings(p)]
def bestshift(F,P,normal):
 area=max(F.area,1e-10);outside=F.difference(P).area
 if outside<max(.01,area*1e-8):return (0.,0.),outside
 vertices=np.array(F.convex_hull.exterior.coords) if F.convex_hull.geom_type=='Polygon' else np.array(F.coords);c=F.centroid;candidates=[(0.,0.)]
 for ring in rings(P):
  coords=list(ring.coords)
  for a,b in zip(coords,coords[1:]):
   line=LineString([a,b]);q=nearest_points(c,line)[1];delta=np.array(b)-a;length=np.linalg.norm(delta)
   if length<.01 or q.distance(c)>7000:continue
   n=np.array([-delta[1],delta[0]])/length;pt=np.array(q.coords[0]);
   if not P.covers(Point(pt+n*1)):n=-n
   if not P.covers(Point(pt+n*1)):continue
   distance=.05-np.min((vertices-pt)@n);v=distance*n
   if np.linalg.norm(v)<=5000 and abs(n@normal)>.95:candidates.append(tuple(v))
 for pp in vertices:
  if not P.covers(Point(pp)):
   q=nearest_points(Point(pp),P)[1];d=np.array(q.coords[0])-pp
   if 1e-9<np.linalg.norm(d)<=5000 and abs((d/np.linalg.norm(d))@normal)>.95:candidates.append(tuple(d*1.0001))
 # Prefer small full containment shifts; otherwise improve coverage and clip the corner.
 scores=[]
 for dx,dy in candidates:
  moved=translate(F,dx,dy);loss=moved.difference(P).area/area;scores.append((loss,math.hypot(dx,dy),dx,dy))
 full=[v for v in scores if v[0]<1e-7]
 if full:score=min(full,key=lambda x:x[1])
 else:
  score=min(scores,key=lambda x:x[0]+x[1]/5000*.05)
  if score[0]>.9:score=(outside/area,0.,0.,0.)
 return (float(score[2]),float(score[3])),outside
plans=[]
for ii,x in enumerate(data['instances']):
 g=data['geometries'][x['geometry_index']];o=g['offset'];v=np.frombuffer(raw,dtype='<f8',count=g['vertices']*3,offset=o).reshape(-1,3)+x['origin_mm'];f=np.frombuffer(raw,dtype='<i4',count=g['triangles']*3,offset=o+g['vertices']*24).reshape(-1,3);tri=v[f];polys=[]
 for t in tri:
  p=Polygon(t[:,:2])
  if p.area>1e-6:polys.append(p)
 F=unary_union(polys) if polys else LineString(v[np.argmax(np.ptp(v[:,:2],axis=0))::max(len(v),1),:2]) if False else None
 if F is None or F.is_empty:F=LineString(v[:,:2]).convex_hull.buffer(.001)
 xy=np.unique(np.round(v[:,:2],4),axis=0);cov=np.cov(xy.T) if len(xy)>1 else np.eye(2);ev,axes=np.linalg.eigh(cov);normal=axes[:,1] if np.ptp(v[:,2])>1000 and np.ptp(v[:,:2],axis=0).max()<450 else axes[:,0]
 zz=levels[x['zone']];lo=float(v[:,2].min());hi=float(v[:,2].max());cuts=[lo]+[z for z,fl in zz if lo+.01<z<hi-.01]+[hi];pieces=[]
 if hi-lo<.01:cuts=[lo,lo+.001]
 # Thin horizontal bands belong to the closest slab level, including bands below that slab.
 thin=hi-lo<=950.01
 for bottom,top in zip(cuts,cuts[1:]):
  if thin:z,fl=min(zz,key=lambda zf:min(abs(zf[0]-lo),abs(zf[0]-hi)))
  else:
   eligible=[zf for zf in zz if zf[0]<=(bottom+top)/2+.01];z,fl=eligible[-1] if eligible else zz[0]
  poly=P[(x['zone'],fl,z)];shift,before=bestshift(F,poly,normal);moved=translate(F,*shift);loss=moved.difference(poly).area;clipped=loss>max(.01,F.area*1e-8);minx,miny,maxx,maxy=moved.bounds;local=poly.intersection(box(minx-1,miny-1,maxx+1,maxy+1));pieces.append({'zmin':bottom,'zmax':top,'slab_z':z,'floor':fl,'shift_xy':list(shift),'outside_before_area':before,'outside_after_shift_area':loss,'footprint_area':F.area,'clip_xy':clipped,'allowed_local':mapping(local),'retained_footprint_fraction':float(moved.intersection(poly).area/max(F.area,1e-10))})
 # Same-floor thin bands need not be cut at internal floor crossings.
 if thin and pieces:
  pieces[0]['zmin']=lo;pieces[0]['zmax']=hi;pieces=pieces[:1]
 needs=any(np.linalg.norm(p['shift_xy'])>.001 or p['clip_xy'] for p in pieces)
 plans.append({'instance_index':ii,'source_index':x['source_index'],'zone':x['zone'],'original_id':json.load(open(src/'facade-created-ids.json'))[ii],'needs_geometry_change':needs,'pieces':pieces})
 if ii%200==0:print(ii,flush=True)
json.dump(plans,open(r/'edge-plan.json','w'),indent=2);summary={'instances':len(plans),'need_change':sum(x['needs_geometry_change'] for x in plans),'pieces':sum(len(x['pieces']) for x in plans if x['needs_geometry_change']),'shifted_pieces':sum(np.linalg.norm(p['shift_xy'])>.001 for x in plans for p in x['pieces']),'clip_pieces':sum(p['clip_xy'] for x in plans for p in x['pieces']),'empty_pieces':[(x['source_index'],p['floor']) for x in plans for p in x['pieces'] if p['retained_footprint_fraction']<1e-6],'max_shift_mm':max(np.linalg.norm(p['shift_xy']) for x in plans for p in x['pieces'])};json.dump(summary,open(r/'edge-plan-summary.json','w'),indent=2,default=lambda x:x.item());print(summary)
