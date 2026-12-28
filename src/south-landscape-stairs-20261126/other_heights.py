import json,itertools,math,numpy as np,importlib.util
from pathlib import Path
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'other-stair-plans.json').read_text());out={};rails=json.loads((W/'rail-plan.json').read_text());C=json.loads((W/'cad-plans.json').read_text())['floors']
def lines(g):return[g]if g.geom_type=='LineString'else[l for q in getattr(g,'geoms',[])for l in lines(q)]
for fl in ['1F','2F']:
 p=J[fl];n=p['riser_count'];lo=0;hi=n*150;cells=[]
 for c in p['cells']:
  if fl=='1F'and c['kind']=='landing':continue # large garden outline is context, not an authorized new garden solid
  cells.append({'kind':c['kind'],'z':lo+(hi-lo)*c['fraction'],'polygon':c['polygon']})
 faces=[]
 for c in cells:faces.append({'kind':'tread','outer':[[*xy,c['z']]for xy in c['polygon']]})
 for a,b in itertools.combinations(cells,2):
  if a['z']==b['z']:continue
  for l in lines(Polygon(a['polygon']).boundary.intersection(Polygon(b['polygon']).boundary)):
   for s,t in zip(l.coords,list(l.coords)[1:]):
    if math.dist(s,t)>.01:faces.append({'kind':'riser','outer':[[*s,a['z']],[*t,a['z']],[*t,b['z']],[*s,b['z']],[*s,a['z']]]})
 # end risers, to local garden elevations. These are end faces, never soffits.
 if fl=='1F':
  xs=sorted({xy[0]for c in cells for xy in c['polygon']});yhi=p['upper_nosing_y'];ylow=p['lower_nosing_y'];ends=[([[xs[0],yhi],[xs[-1],yhi]],1350,1500),([[xs[0],ylow],[xs[-1],ylow]],150,0)]
 else:
  u=np.array(p['U']);v=np.array(p['V']);foot=Polygon(p['footprint']);ends=[]
  for station,a,b in [(p['stations'][0],150,0),(p['stations'][-1],4950,5100)]:
   s=LineString([v*station-u*200000,v*station+u*200000])
   # Use source outer segment precisely instead of buffer rectangle.
   ring=p['footprint']
   for x,y in zip(ring,ring[1:]):
    if math.dist(x,y)>.01 and abs(np.dot(np.array(x),v)-station)<.01 and abs(np.dot(np.array(y),v)-station)<.01:ends.append(([x,y],a,b))
 for e,a,b in ends:
  s,t=e;faces.append({'kind':'riser','outer':[[*s,a],[*t,a],[*t,b],[*s,b],[*s,a]]})
 out[fl]={'lower':lo,'upper':hi,'riser':150,'count':n,'cells':cells,'faces':faces,'mode':'solid'if fl=='1F'else'open treads/risers'}
 # 1F lacks supplied railing lines: two true side edges, 50mm inside; higher landing is south.
 if fl=='1F':
  xs=sorted({xy[0]for c in cells for xy in c['polygon']})
  for side,x in [('west',xs[0]+50),('east',xs[-1]-50)]:
   ps=[[x,p['lower_nosing_y']+300,1100],[x,p['lower_nosing_y'],1250],[x,p['upper_nosing_y'],2600],[x,p['upper_nosing_y']-300,2600]];rails['paths'].append({'key':'1F|garden|landscape-1F-'+side,'floor':'1F','upper':'garden','core':'landscape-1F','method':'CAD actual stair sides, 50mm inset; local 150mm risers','points':ps})
 else:
  v=np.array(p['V']);st=p['stations']
  def zz(xy):
   s=float(np.dot(xy,v));idx=max(0,min(32,int(np.searchsorted(st,s,side='right')-1)));a,b=st[idx:idx+2]
   if b-a>500:return 2550
   # slope through true step noses, plateau at central landing
   return min(5100,max(0,(idx+1+(s-a)/(b-a))*150))
  for r in C[fl]:
   if r['layer']!='建-三维-栏杆':continue
   a,b=map(np.array,r['points']);d=b-a;ss=float(np.dot(a,v));ee=float(np.dot(b,v));cuts=[0,1]+[(t-ss)/(ee-ss)for t in st if ss<t<ee];ps=[]
   for t in sorted(set(cuts)):
    xy=a+d*t;ps.append(xy.tolist()+[zz(xy)+1100])
   rails['paths'].append({'key':'2F|garden|landscape-2F-'+str(r['index']),'floor':'2F','upper':'garden','core':'landscape-2F','method':'exact CAD railing centerline; local 150mm risers and intermediate landing','points':ps})
(W/'other-surfaces.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));(W/'rail-plan-final.json').write_text(json.dumps(rails,ensure_ascii=False,indent=2));print({f:{'lower':p['lower'],'upper':p['upper'],'count':p['count']}for f,p in out.items()});print('allrails',len(rails['paths']))
