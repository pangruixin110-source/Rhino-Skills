from pathlib import Path
import json
from shapely.geometry import Polygon,Point
W=Path(__file__).resolve().parent;ground=json.loads((W/'all-support-surfaces.json').read_text());H=json.loads((W/'handrail-final-report.json').read_text());K={r['index']:r['key']for r in H['records']};rows=json.loads((W/'gh-initial-lines.json').read_text());out=[];bad=[]
for r in rows:
 key=K[r['branch']];selected=[a for a in ground if(key.startswith('GF')and a['key'].startswith('GF'))or(key.startswith('garden')and(a['key']=='garden-1F'or a['z']==0))or(key.startswith('curved')and(a['key']=='curved-2F'or a['z']==0 or a['key'].startswith('2F-')))or(key.startswith('grand')and(a['key']=='grand-3F'or a['key'].startswith('2F-')))];surfaces=[(Polygon(a['outer'],a['holes']),a['z'])for a in selected];lengths=[];feet=[]
 for a,b in r['lines']:
  p=Point(a[:2]);zs=[z for poly,z in surfaces if poly.distance(p)<.02];assert zs,('unseated post',a);base=max(zs);length=a[2]-base;assert length>500,('short',r['branch'],a,base,length);lengths.append(length);feet.append(base)
 out.append({'branch':r['branch'],'lengths':lengths,'foot_z':feet})
(W/'post-lengths.json').write_text(json.dumps(out,indent=2));print('posts',sum(len(r['lengths'])for r in out),'length range',min(v for r in out for v in r['lengths']),max(v for r in out for v in r['lengths']))
