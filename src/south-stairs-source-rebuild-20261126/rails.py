from pathlib import Path
import json,numpy as np,math
from shapely.geometry import Polygon,LineString,Point
W=Path(__file__).resolve().parent;R=W.parent/'south-2f-raised-playground-20261126';J=json.loads((W/'plans.json').read_text());dx=J['dx'];C=json.loads((R/'cad-plans.json').read_text());B=J['grand']['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V']);ground=[]
for a in J['finish']:ground.append((Polygon(a['outer']),a['top_z']))
cc=json.loads((R/'connection-plans.json').read_text())
for key in ['south','middle','north']:
 for c in cc[key]['cells']:ground.append((Polygon([[x+dx,y]for x,y in c['polygon']]),c['z']))
for f in json.loads((R/'actual-faces.json').read_text()):
 if f['role']!='slab_solid_120'or f['z']not in[4800,5400]:continue
 outer=next(l['points']for l in f['loops']if l['type']=='Outer');holes=[l['points']for l in f['loops']if l['type']=='Inner'];ground.append((Polygon([p[:2]for p in outer],[[p[:2]for p in h]for h in holes]),f['z']))
def height(xy):
 p=Point(xy);zs=[z for poly,z in ground if poly.distance(p)<.02];assert zs,('no tread/floor',xy);return max(zs)
paths=[]
def append(key,floor,points):paths.append({'key':key,'floor':floor,'upper':'3F'if floor=='3F'else'2F','core':'landscape-grand'if floor=='3F'else'landscape-'+key,'xy':points,'method':'actual CAD rail / 50mm inset side; rail height1100 above tread noses, posts adjusted to actual treads'})
for key in ['south','middle','north']:
 sec=J['assemblies'][key]['sections'];x0=sec[0]['a'][0];x1=sec[-1]['a'][0];y0=sec[0]['a'][1];y1=sec[0]['b'][1]
 for side,y in [('sideA',y0+50),('sideB',y1-50)]:append(key+'-'+side,'2F',[[x0,y],[x1,y]])
refs={r['index']:r for r in C[1]['objects']}
for i in [56,57,54]:append('long-'+str(i),'2F',[[x+dx,y]for x,y in refs[i]['points']])
refs={r['index']:r for r in C[2]['objects']}
for i,edge,side in [(144,128,1),(145,133,-1)]:
 p,q=map(np.array,refs[i]['points']);q=p+(q-p)*(7450/7500);elbow=np.array(refs[edge]['points'][0])+U*side*50-V*50;e=np.array(refs[edge]['points'][-1])+U*side*50;append('grand-outer-'+str(i),'3F',[[p[0]+dx,p[1]],[q[0]+dx,q[1]],[elbow[0]+dx,elbow[1]],[e[0]+dx,e[1]]])
def move(p,du=0,dv=0):r=np.array(p)+U*du+V*dv;return[r[0]+dx,r[1]]
south=[]
for i in [118,119,120,121,122]:south.extend(move(p,du=-50)for p in reversed(refs[i]['points']))
north=[]
for i in [127,126,125,124,123]:north.extend(move(p,du=50)for p in refs[i]['points'])
bridge=[move(refs[132]['points'][0],50),move(refs[132]['points'][-1],50,-50),move(refs[137]['points'][-1],-50,-50),move(refs[137]['points'][0],-50)]
append('grand-inner-stage','3F',south+bridge+list(reversed(north)))
# Sample route/actual tread intersections. At a nose use the higher adjacent tread,
# giving a smooth pitch line while leaving the variable post length to reach the real surface.
for path in paths:
 pp=path['xy'];result=[]
 for a,b in zip(pp,pp[1:]):
  a=np.array(a);b=np.array(b);d=b-a;l=LineString([a,b]);cuts=[0.,1.]
  for p,z in ground:
   g=l.intersection(p.boundary)
   def points(g):
    if g.is_empty:return[]
    if g.geom_type=='Point':return[g]
    if g.geom_type in ['LineString','LinearRing']:return[Point(g.coords[0]),Point(g.coords[-1])]
    return[q for x in getattr(g,'geoms',[])for q in points(x)]
   cuts.extend(l.project(p)/l.length for p in points(g))
  cuts=sorted(set(round(t,10)for t in cuts if 0<=t<=1));cuts=[t for k,t in enumerate(cuts)if k==0 or(t-cuts[k-1])*l.length>.02]
  if cuts[-1]!=1:cuts.append(1.)
  levels=[height(a+d*(x+y)/2)for x,y in zip(cuts,cuts[1:])]
  for k,t in enumerate(cuts):
   if 0<k<len(cuts)-1 and abs(levels[k]-levels[k-1])<.001:continue
   xy=a+d*t;z=max(max(levels[max(0,k-1):min(len(levels),k+1)]),height(xy))+1100
   p=[float(xy[0]),float(xy[1]),z]
   if not result or math.dist(result[-1],p)>.02:result.append(p)
 # Weld coincident route vertices and keep physical corner changes.
 clean=[]
 for p in result:
  if clean and math.dist(p[:2],clean[-1][:2])<.02:clean[-1][2]=max(clean[-1][2],p[2])
  else:clean.append(p)
 path['points']=clean;del path['xy'];assert len(clean)>=2
(W/'support-surfaces.json').write_text(json.dumps([{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors],'z':z}for p,z in ground]));(W/'rail-plan-final.json').write_text(json.dumps({'paths':paths},ensure_ascii=False,indent=2));print('rail paths',len(paths),[(r['key'],len(r['points']))for r in paths])
