import json,math,numpy as np
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'cad-plans.json').read_text())['floors'];R={}
# 1F: ten nosing lines, nine intervening treads; upper landing lies south of them.
r={x['index']:x for x in J['1F']};xs=sorted(p[0]for p in r[8]['points']);ys=sorted({round(p[1],5)for k in range(8,18)for p in r[k]['points']});cells=[]
for k,(a,b)in enumerate(zip(ys,ys[1:])):cells.append({'kind':'tread','fraction':(9-k)/10,'polygon':[[xs[0],a],[xs[1],a],[xs[1],b],[xs[0],b],[xs[0],a]]})
# fractions measured from low north to high south; final landing is the tenth rise.
landing=r[0]['points'];cells.append({'kind':'landing','fraction':1,'polygon':landing});R['1F']={'riser_count':10,'cells':cells,'width':xs[1]-xs[0],'direction':'up towards -Y; CAD upper landing at south','lower_front':[[xs[0],ys[-1]],[xs[1],ys[-1]]],'upper_nosing_y':ys[0],'lower_nosing_y':ys[-1]}
# 2F: source cross-lines are parallel; central 1600mm interval is a landing, not a huge tread.
rs=J['2F'];outer=next(x for x in rs if x['index']==27)['points'];bottom=next(x for x in rs if x['index']==161)['points'];foot=Polygon(outer+[bottom[0],outer[0]]);assert foot.is_valid
cross=[x for x in rs if x['layer']=='建-墙-砖'and len(x['points'])==2 and x['index']!=161];u=np.array(cross[0]['points'][-1])-np.array(cross[0]['points'][0]);u/=np.linalg.norm(u);v=np.array([u[1],-u[0]])
if v[0]<0:v=-v
# Include outer edge segments at both ends.
for p,q in zip(outer,outer[1:]):
 e=np.array(q)-p
 if abs(np.dot(e/np.linalg.norm(e),u))>.9999:cross.append({'points':[p,q]})
stations=sorted({round(float(np.dot(np.array(x['points']).mean(axis=0),v)),4)for x in cross});assert len(stations)==34,stations
cells=[]
for i,(a,b)in enumerate(zip(stations,stations[1:])):
 p=Polygon([v*a+u*(-200000),v*b+u*(-200000),v*b+u*200000,v*a+u*200000]).intersection(foot);assert p.geom_type=='Polygon'
 # 16 regular treads, shared landing at 17/34, then 16 regular treads. Upper floor is rise 34.
 cells.append({'kind':'landing'if b-a>500 else'tread','fraction':(i+1)/34,'polygon':list(p.exterior.coords),'depth':b-a})
assert sum(x['kind']=='landing'for x in cells)==1;assert abs(sum(Polygon(c['polygon']).area for c in cells)-foot.area)<.1
R['2F']={'riser_count':34,'cells':cells,'direction':'up towards +X; CAD down arrows point -X','U':u.tolist(),'V':v.tolist(),'stations':stations,'footprint':list(foot.exterior.coords)}
(W/'other-stair-plans.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print({k:{'cells':len(v['cells']),'riser_count':v['riser_count']}for k,v in R.items()})
