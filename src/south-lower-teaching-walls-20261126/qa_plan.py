from pathlib import Path
import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;P=json.loads((W/'new-plan.json').read_text());R={}
for fl,p in P.items():
 rooms=[];tests=[];g=unary_union([Polygon(q['outer'],q['holes'])for q in p['full_material']]);z0=p['z'];z1=p['wall_top']
 for q in p['full_material']:
  for i,h in enumerate(q['holes']):
   a=Polygon(h)
   if a.area<1e5:continue
   r=a.representative_point();rooms.append({'id':fl+'-room-'+str(len(rooms)),'xy':[r.x,r.y],'z0':z0+.1,'z1':z1-.1})
 source=json.loads((W/(fl+'-source.json')).read_text())['items']
 for idx in ([298]if fl=='1F'else[200,204,205,218]):
  q=Polygon(source[idx]['points']);r=q.representative_point();assert not g.covers(r);rooms.append({'id':fl+'-source-void-'+str(idx),'xy':[r.x,r.y],'z0':z0+.1,'z1':z1-.1})
 for label,key,bot,top in [('door','door_opening_regions',z0,z0+2200),('window','window_regions',p['window_sill'],p['window_head'])]:
  for i,a in enumerate(p[key]):
   r=Polygon(a['outer'],a['holes']).representative_point();assert g.covers(r);tests.append({'id':label+str(i),'point':[r.x,r.y,(bot+top)/2],'solid':False});tests.append({'id':label+str(i)+'-header','point':[r.x,r.y,(top+z1)/2],'solid':True})
 R[fl]={'rooms':rooms,'tests':tests}
(W/'qa-plan.json').write_text(json.dumps(R,ensure_ascii=False,indent=2));print({f:{'rooms':len(q['rooms']),'opening_probes':len(q['tests'])}for f,q in R.items()})
