from pathlib import Path
import json,math,numpy as np
from shapely.geometry import Polygon,Point,LineString
W=Path(__file__).resolve().parent;J=json.loads((W/'stairs-plan.json').read_text());C=json.loads((W/'cad-plans.json').read_text());dx=J['dx'];ground=json.loads((W/'support-surfaces.json').read_text())+json.loads((W/'floor-support.json').read_text());ps=[(Polygon(r['outer'],r['holes']),r['z'])for r in ground];paths=[]
def height(xy):
 zs=[z for p,z in ps if p.distance(Point(xy))<.02];assert zs,('No support',xy);return max(zs)
def add(key,floor,xy,**more):paths.append({'key':key,'floor':floor,'upper':floor,'core':key.split('-rail')[0],'xy':xy,**more})
# GF shared small flights: true sloping south cap and two horizontal intermediate/north bays.
x0=120972.79187254;x1=x0+2700
for tag,y0,y1 in [('south-low',30958.6,32775.42),('south-high',32646.04,34462.86)]:
 shift=50 if tag.endswith('low')else-50;add('GF-wide-rail-'+tag,'GF',[[x0,y0+shift],[x1,y1+shift]])
for tag,y in [('middle-low',49460.45890054+50),('middle-high',51816.77292758-50),('north-low',67266.7729255+50),('north-high',69016.7729256-50)]:add('GF-wide-rail-'+tag,'GF',[[x0,y],[x1,y]])
# GF-L cap-side routes follow actual run ends.
P=Polygon(J['assemblies']['GF-L']['cells'][0]['outer']);allfoot=__import__('shapely.ops',fromlist=['unary_union']).unary_union([Polygon(c['outer'])for c in J['assemblies']['GF-L']['cells']]);x=125897.7899459+50;cut=allfoot.intersection(LineString([[x,68000],[x,78000]]));ya,yb=cut.bounds[1],cut.bounds[3];add('GF-L-rail-left','GF',[[x,ya+10],[x,yb-10]])
y=76416.25643299-50;cut=allfoot.intersection(LineString([[125000,y],[135000,y]]));xa,xb=cut.bounds[0],cut.bounds[2];add('GF-L-rail-top','GF',[[xa+10,y],[xb-10,y]])
# Filled1F garden platform and stair.
a=J['assemblies']['garden-1F'];foot=__import__('shapely.ops',fromlist=['unary_union']).unary_union([Polygon(c['outer'])for c in a['cells']]);xmin,ymin,xmax,ymax=foot.bounds
for tag,x in [('west',xmin+50),('east',xmax-50)]:add('garden-1F-rail-'+tag,'1F',[[x,ymin],[x,ymax]])
# Native curved paths are lifted analytically later; keep originalCADarc/line identities.
add('curved-2F-rail-outer','2F',None,native_xy_indices=[178,179]);add('curved-2F-rail-inner','2F',None,native_xy_indices=[180])
for i,side in [(250,'south'),(251,'north')]:r=next(r for r in C[6]['objects']if r['index']==i);add('grand-3F-rail-'+side,'3F',[[x+dx,y]for x,y in r['points']])
old=json.loads((W.parent/'south-stairs-source-rebuild-20261126/rail-plan-final.json').read_text());inner=next(r for r in old['paths']if r['key']=='grand-inner-stage');add('grand-3F-rail-inner','3F',[p[:2]for p in inner['points']])
def points(g):
 if g.is_empty:return[]
 if g.geom_type=='Point':return[g]
 if g.geom_type in['LineString','LinearRing']:return[Point(g.coords[0]),Point(g.coords[-1])]
 return[q for x in getattr(g,'geoms',[])for q in points(x)]
for path in paths:
 if path.get('native_xy_indices'):continue
 floor=path['floor']
 selected=[r for r in ground if (floor=='GF'and r['key'].startswith('GF'))or(floor=='1F'and(r['key']=='garden-1F'or r['z']==0))or(floor=='3F'and(r['key']=='grand-3F'or r['key'].startswith('2F-')))]
 ps=[(Polygon(r['outer'],r['holes']),r['z'])for r in selected]
 result=[]
 for aa,bb in zip(path['xy'],path['xy'][1:]):
  a=np.array(aa);b=np.array(bb);d=b-a;l=LineString([a,b]);cuts=[0.,1.]
  if l.length<.02:continue
  for p,z in ps:cuts.extend(l.project(q)/l.length for q in points(l.intersection(p.boundary)))
  cuts=sorted(set(round(t,10)for t in cuts if 0<=t<=1));cuts=[t for k,t in enumerate(cuts)if k==0 or(t-cuts[k-1])*l.length>.02]
  if cuts[-1]!=1:cuts.append(1.)
  levels=[height(a+d*(x+y)/2)for x,y in zip(cuts,cuts[1:])]
  for k,t in enumerate(cuts):
   if 0<k<len(cuts)-1 and abs(levels[k]-levels[k-1])<.001:continue
   xy=a+d*t;z=max(max(levels[max(0,k-1):min(len(levels),k+1)]),height(xy))+1100;v=[float(xy[0]),float(xy[1]),z]
   if not result or math.dist(result[-1],v)>.02:result.append(v)
 clean=[]
 for p in result:
  if clean and math.dist(p[:2],clean[-1][:2])<.02:clean[-1][2]=max(clean[-1][2],p[2])
  else:clean.append(p)
 assert len(clean)>=2;path['points']=clean;del path['xy']
(W/'rail-plan-final.json').write_text(json.dumps({'paths':paths},ensure_ascii=False,indent=2));(W/'all-support-surfaces.json').write_text(json.dumps(ground));print('Rail routes',len(paths),[(r['key'],len(r.get('points',[])))for r in paths])
