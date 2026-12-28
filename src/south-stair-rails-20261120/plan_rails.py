import json,math,collections
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
import numpy as np
R=Path(__file__).resolve().parent;rows=json.loads((R/'stair-surfaces.json').read_text());groups=collections.defaultdict(list)
for o in rows:
 u=o['us'];groups[(u['AIFloor'],u.get('StairUpperFloor',u['AIFloor']),u['StairCore'])].append(o)
plan=json.loads((R.parent/'south-stairs-all-20261118/all-plan-final.json').read_text());sample=json.loads((R/'sample-survey.json').read_text());result=[];summ=[];errors=[]
def arr(x):return np.array(x,dtype=float)
def dot(a,b):return float(np.dot(a,b))
def poly(face):
 p=Polygon([x[:2]for x in face['loops'][0]],[[x[:2]for x in l]for l in face['loops'][1:]]);return p.buffer(0)
def clean(ps):
 out=[]
 for p in ps:
  p=list(map(float,p))
  if not out or math.dist(p,out[-1])>.05:out.append(p)
 changed=True
 while changed:
  changed=False
  for i in range(1,len(out)-1):
   a=arr(out[i])-arr(out[i-1]);b=arr(out[i+1])-arr(out[i]);cross=np.linalg.norm(np.cross(a,b))/(np.linalg.norm(a)*np.linalg.norm(b))
   if cross<1e-6 and dot(a,b)>0:out.pop(i);changed=True;break
 return out

def store(key,ps,source,side):
 ps=clean(ps)
 if len(ps)<2:return
 result.append({'key':'|'.join(key),'floor':key[0],'upper':key[1],'core':key[2],'side':side,'points':ps,'method':source})

for key,objs in groups.items():
 start=len(result)
 if key[2]=='N01':
  dz={'4F':-3800,'5F':0}[key[0]]
  for i,c in enumerate(x for x in sample['objects']if x['layer']=='扶手线'):
   ps=[s['start']for s in c['segments']]+[c['segments'][-1]['end']];store(key,[[x,y,z+dz]for x,y,z in ps],'exact_user_reference_translated',str(i))
 elif key[2]in ['2301','LOCAL-3F-3']:
  a=next(x for x in plan['assemblies']if x['key']==key[2]);rr=a['variable_rungs'];h=a['riser']
  for side in [0,1]:
   ps=[[p[side][0],p[side][1],a['z']+(i+1)*h+900]for i,p in enumerate(rr)];store(key,ps,'variable_width_tread_endpoints',str(side))
 elif key[2]=='GF-EXTERIOR-GRAND':
  a=plan['contour_stairs'][0]
  for side,vi in enumerate([0,2]):
   ps=[[p['outer'][vi][0],p['outer'][vi][1],a['z']+(i+1)*150+900]for i,p in enumerate(a['treads'])];store(key,ps,'folded_steps_two_side_endpoints',str(side))
 else:
  parts=[];flights=[]
  for o in objs:
   if not o['faces']:continue
   region=unary_union([poly(ff)for ff in o['faces']]);faces=sorted(o['faces'],key=lambda x:x['z']);part={'poly':region,'type':'platform','z':max(f['z']for f in faces),'id':o['id']}
   if len(faces)>1 and o['diagonal_edges']:
    line=max(o['diagonal_edges'],key=lambda e:math.dist(e[0],e[1]));pa,pb=line
    if pa[2]>pb[2]:pa,pb=pb,pa
    u=arr(pb[:2])-arr(pa[:2]);u/=np.linalg.norm(u);n=arr([-u[1],u[0]]);f0,f1=faces[0],faces[-1];q0=min(dot(arr(p[:2]),u)for p in f0['loops'][0]);q1=min(dot(arr(p[:2]),u)for p in f1['loops'][0]);ws=[dot(arr(p[:2]),n)for f in faces for p in f['loops'][0]]
    if q1-q0>10:
     part.update(type='flight',u=u,n=n,q0=q0,q1=q1,z0=f0['z'],z1=f1['z'],w0=min(ws),w1=max(ws));flights.append(part)
   parts.append(part)
  if not flights:errors.append([key,'no flights']);continue
  region=unary_union([p['poly']for p in parts]).buffer(.02).buffer(-.02).simplify(1.1,preserve_topology=True)
  polys=list(region.geoms)if isinstance(region,MultiPolygon)else[region]
  for pi,pg in enumerate(polys):
   pg=orient(pg,sign=1)
   for ri,ring in enumerate([pg.exterior]+list(pg.interiors)):
    xy=[arr(p)for p in ring.coords[:-1]];N=len(xy);excluded=[];insets=[]
    turns=[np.cross(xy[i]-xy[i-1],xy[(i+1)%N]-xy[i])for i in range(N)]
    for i in range(N):
     a,b=xy[i],xy[(i+1)%N];v=b-a;L=np.linalg.norm(v);mid=(a+b)/2;cap=False
     if L<.1:excluded.append(True);insets.append(0);continue
     for f in flights:
      if abs(dot(v/L,f['u']))>.25:continue
      q=dot(mid,f['u']);wlo=min(dot(a,f['n']),dot(b,f['n']));whi=max(dot(a,f['n']),dot(b,f['n']));overlap=min(whi,f['w1'])-max(wlo,f['w0'])
      qdist=min(abs(q-f['q0']),abs(q-f['q1']))
      terminal=(f['z0']<=min(ff['z0']for ff in flights)+.1 and q<=f['q0'])or(f['z1']>=max(ff['z1']for ff in flights)-.1 and q>=f['q1'])
      if overlap>min(50,L*.25)and(qdist<3 or(terminal and qdist<10000)):cap=True;break
     inner=(ri>0 or turns[i]<-1 or turns[(i+1)%N]<-1);excluded.append(cap);insets.append(0 if cap or inner else 40)
    if not any(excluded):
     # A complete closed void boundary is a guard, while a solid platform perimeter needs only the non-entry edges.
     if ri==0:errors.append([key,'closed outer boundary without entry',pi]);continue
    offsets=[]
    for i in range(N):
     v=xy[(i+1)%N]-xy[i];v/=np.linalg.norm(v);offsets.append((xy[i]+arr([-v[1],v[0]])*insets[i],v))
    corners=[]
    for i in range(N):
     a,u=offsets[i-1];b,v=offsets[i];mat=np.column_stack((u,-v));det=np.linalg.det(mat)
     corners.append(a+u*np.linalg.solve(mat,b-a)[0]if abs(det)>1e-8 else b)
    runs=[]
    if any(excluded):
     idx=(next(i for i,x in enumerate(excluded)if x)+1)%N;chain=[]
     for j in range(N):
      i=(idx+j)%N
      if excluded[i]:
       if chain:runs.append(chain);chain=[]
      else:chain.append(i)
     if chain:runs.append(chain)
    else:runs=[list(range(N))]
    for ci,chain in enumerate(runs):
     pieces=[]
     for ei in chain:
      a,b=corners[ei],corners[(ei+1)%N];v=b-a;L=np.linalg.norm(v)
      if L<.1:continue
      line=LineString([a,b]);ts=[0.,1.]
      for p in parts:
       g=line.intersection(p['poly'].boundary)
       pts=[]
       if g.geom_type=='Point':pts=[g]
       elif g.geom_type=='MultiPoint':pts=list(g.geoms)
       elif g.geom_type in ['LineString','LinearRing']:pts=[Point(x)for x in g.coords]
       elif hasattr(g,'geoms'):
        for gg in g.geoms:
         if gg.geom_type=='Point':pts.append(gg)
         elif hasattr(gg,'coords'):pts.extend(Point(x)for x in gg.coords)
       ts.extend(line.project(p)/L for p in pts)
      ts=sorted(set(round(t,8)for t in ts));
      for t0,t1 in zip(ts,ts[1:]):
       if (t1-t0)*L<1.2:continue
       x0=a+v*t0;x1=a+v*t1;m=(x0+x1)/2;hits=[p for p in parts if p['poly'].distance(Point(m))<1.2]
       if not hits:hits=[min(parts,key=lambda p:p['poly'].distance(Point(m)))]
       p=next((p for p in hits if p['type']=='platform'),hits[0]);inner=insets[ei]==0
       if p['type']=='flight':
        u=p['u'];slope=(p['z1']-p['z0'])/(p['q1']-p['q0']);coef=u*slope;const=p['z0']+900-p['q0']*slope
       else:coef=arr([0,0]);const=p['z']+(900 if inner else 1100)
       pieces.append({'a':x0,'b':x1,'coef':coef,'const':const,'type':p['type'],'inner':inner})
     # Keep reference landing height: outer 1100, inner crossover at midpoint of adjacent sloping rails.
     for i,p in enumerate(pieces):
      if p['type']=='platform'and p['inner']:
       k=i
       while k>0 and pieces[k-1]['type']=='platform'and pieces[k-1]['inner']:k-=1
       l=i
       while l+1<len(pieces)and pieces[l+1]['type']=='platform'and pieces[l+1]['inner']:l+=1
       if k>0 and l+1<len(pieces):p['const']=(dot(pieces[k-1]['coef'],pieces[k-1]['b'])+pieces[k-1]['const']+dot(pieces[l+1]['coef'],pieces[l+1]['a'])+pieces[l+1]['const'])/2
     for p,q in zip(pieces,pieces[1:]):
      v=p['b']-p['a'];u=q['b']-q['a']
      if np.linalg.norm(v)<1 or np.linalg.norm(u)<1:continue
      if abs(float(np.cross(v,u)))/(np.linalg.norm(v)*np.linalg.norm(u))<.001 and p['type']!=q['type']:
       d=v/np.linalg.norm(v);den=dot(p['coef']-q['coef'],d)
       if abs(den)>.001:
        delta=(dot(q['coef']-p['coef'],p['b'])+q['const']-p['const'])/den
        if abs(delta)<800:p['b']=p['b']+d*delta;q['a']=p['b']
     ps=[]
     for p in pieces:
      for x in [p['a'],p['b']]:ps.append([x[0],x[1],dot(p['coef'],x)+p['const']])
     if ps:store(key,ps,'stair_perimeter_ports_900_slope_1100_landing',f'{pi}-{ri}-{ci}')
 summ.append({'key':'|'.join(key),'paths':len(result)-start,'stairs':len(objs)})
(R/'rail-plan.json').write_text(json.dumps({'paths':result,'assemblies':summ,'errors':errors},ensure_ascii=False,indent=2));print(json.dumps({'assemblies':len(groups),'paths':len(result),'counts':collections.Counter(s['paths']for s in summ),'errors':errors},ensure_ascii=False,indent=2))
