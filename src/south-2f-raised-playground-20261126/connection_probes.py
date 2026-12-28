import json,numpy as np
from pathlib import Path
from shapely.geometry import Polygon,Point
W=Path(__file__).resolve().parent;C=json.loads((W/'connection-plans.json').read_text());dx=json.loads((W/'alignment.json').read_text())['dx'];probes=[]
for k in ['south','middle','north']:
 ps=C[k]['cells'];p=Polygon(ps[0]['polygon']);q=Polygon(ps[-1]['polygon']);y=(max(p.bounds[1],q.bounds[1])+min(p.bounds[3],q.bounds[3]))/2;probes.extend([{'key':k+' low','xyz':[p.bounds[0]+dx-50,y,4800]},{'key':k+' high','xyz':[q.bounds[2]+dx+50,y,5400]}])
# raised floor beyond the long-stair upper edge
p=Polygon(C['long']['cells'][-1]['polygon']);ring=list(p.exterior.coords);v=np.array(C['long']['V']);st=C['long']['stations'][-1]
for a,b in zip(ring,ring[1:]):
 if abs(np.array(a)@v-st)<.02 and abs(np.array(b)@v-st)<.02:
  mid=(np.array(a)+b)/2+v*50;probes.append({'key':'long upper floor','xyz':[mid[0]+dx,mid[1],5400]})
p=Polygon([a[:2]for a in C['ramp']['outer']]);probes.extend([{'key':'ramp low','xyz':[p.bounds[0]-50,p.centroid.y,4800]},{'key':'ramp high','xyz':[p.bounds[2]+50,p.centroid.y,5400]}])
B=json.loads((W/'grand-regions.json').read_text())['basis'];o=np.array(B['O']);u=np.array(B['U']);v=np.array(B['V']);rs=json.loads((W/'grand-regions.json').read_text())['regions']
for i in [22,32]:
 p=Polygon(next(q['outer']for q in rs if q['index']==i));inter=p.intersection(__import__('shapely').geometry.LineString([[-5000,8550.0378],[30000,8550.0378]]));# use extrema at final CAD edge
 pts=[a for a in p.exterior.coords if abs(a[1]-8550.0378)<.01];a=np.mean(pts,axis=0);xy=o+u*a[0]+v*(a[1]+50);probes.append({'key':'grand playground end '+str(i),'xyz':[xy[0]+dx,xy[1],5400]})
old=json.loads((W/'baseline-2F-faces.json').read_text())[0];air=[]
for i in [5,6,7]:
 p=Polygon(old['loops'][i]['points']);a=p.representative_point();air.append({'id':'original-stair-opening-'+str(i),'xy':[a.x,a.y],'z0':4680,'z1':4800})
(W/'connection-probes.json').write_text(json.dumps({'floor_probes':probes,'air_columns':air},indent=2));print(probes)
