import json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,MultiPoint
from shapely.ops import unary_union
R=Path(__file__).resolve().parent;O=R.parent/'south-stairs-20261118';P=json.load(open(R/'all-plan-final.json'));cs=json.load(open(O/'stair-clusters-draft.json'));cs={(c['floor'],c['cluster']):c for c in cs};lands=[]
def polygons(g):return[g]if g.geom_type=='Polygon'else[p for p in getattr(g,'geoms',[])if p.geom_type=='Polygon']
def ser(p):return{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
for a in P['assemblies']:
 if not a['local']or not a.get('drop_enabled')or not a['runs']:continue
 r=a['runs'][-1];u=np.array(r['u']);n=np.array(r['n']);sg=r.get('sign',1);qt=r['q1']if sg==1 else r['q0'];c=cs[(a['source_floor'],a['source_group'])];pts=np.array([p for ps in c['points']for p in ps]);ww=pts@u;qq=pts@n;qe=float(qq.max())if sg==1 else float(qq.min())
 if abs(qe-qt)<20:continue
 whi=float(ww.max());wlo=float(ww.min());region=Polygon([u*w+n*q for w,q in[(wlo,qt),(whi,qt),(whi,qe),(wlo,qe)]]).intersection(MultiPoint(pts).convex_hull)
 if region.area<10000:continue
 room=Polygon(a['drop_polygon']['outer'],a['drop_polygon'].get('holes',[]));rq=np.array(room.exterior.coords)@n;qwall=float(rq.max())if sg==1 else float(rq.min())
 if room.covers(region.representative_point())and 0<(qwall-qe)*sg<1000:
  ext=Polygon([u*w+n*q for w,q in[(wlo,qe),(whi,qe),(whi,qwall),(wlo,qwall)]]).intersection(room);region=unary_union([region,ext])
 for p in polygons(region):lands.append({'key':a['key'],'floor':a['lo'],'z':P['floor_z'][a['lo']],'polygon':ser(p),'area':p.area})
P['top_landings']=lands;json.dump(P,open(R/'all-plan-final.json','w'),ensure_ascii=False,indent=2);print([(p['key'],round(p['area']/1e6,2))for p in lands])
