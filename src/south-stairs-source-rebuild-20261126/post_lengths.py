from pathlib import Path
import json
from shapely.geometry import Polygon,Point
W=Path(__file__).resolve().parent;surfaces=[(Polygon(r['outer'],r['holes']),r['z'])for r in json.loads((W/'support-surfaces.json').read_text())];rows=json.loads((W/'gh-initial-lines.json').read_text());out=[];bad=[]
for r in rows:
 lengths=[];feet=[]
 for a,b in r['lines']:
  p=Point(a[:2]);zs=[z for poly,z in surfaces if poly.distance(p)<.02];assert zs,('unseated post',a);base=max(zs);length=a[2]-base;assert length>500,('short',r['branch'],a,base,length);lengths.append(length);feet.append(base)
 out.append({'branch':r['branch'],'lengths':lengths,'foot_z':feet})
(W/'post-lengths.json').write_text(json.dumps(out,indent=2));print('posts',sum(len(r['lengths'])for r in out),'length range',min(v for r in out for v in r['lengths']),max(v for r in out for v in r['lengths']))
