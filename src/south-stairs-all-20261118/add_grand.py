import json
from pathlib import Path
from shapely.geometry import LineString,Polygon
R=Path(__file__).resolve().parent;d=json.load(open(R/'all-plan-final.json'));rows=json.load(open(R/'grand-contours.json'));paths=[]
for row in rows:
 p=row['points'];end=p[-1]
 if end[1]>76416.256433:
  a=p[-2];t=(76416.25643298985-a[1])/(end[1]-a[1]);p=p[:-1]+[[a[0]+t*(end[0]-a[0]),76416.25643298985]]
 paths.append(p)
# Outer bottom to inner top. The common CAD transverse end is the stair's plan boundary.
paths.reverse();last=paths[-1];offset=LineString(last).parallel_offset(1,'left');paths.append(list(offset.coords));cells=[]
for i in range(9):
 p=Polygon(paths[i]+list(reversed(paths[i+1])));
 if not p.is_valid:p=p.buffer(0)
 assert p.geom_type=='Polygon'and p.area>1
 cells.append({'outer':list(p.exterior.coords),'holes':[]})
d['contour_stairs']=[{'key':'GF-EXTERIOR-GRAND','floor':'GF','N':9,'height':1350,'riser':150,'z':-5850,'treads':cells,'floor_cut':False,'reason':'Exterior staircase: native probes confirm no GF building slab under its tread footprint. Ramp rail/marking lines are not stair risers.'}];json.dump(d,open(R/'all-plan-final.json','w'),ensure_ascii=False,indent=2);print('exterior grand stair added: 9 risers')
