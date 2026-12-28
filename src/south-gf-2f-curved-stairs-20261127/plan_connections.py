from pathlib import Path
import json
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
W=Path(__file__).resolve().parent;J=json.loads((W/'cad-plans.json').read_text());S=json.loads((W/'stairs-plan.json').read_text());dx=S['dx'];out={'walls':{},'ramps':[]}
def geom(frame,i):return next(r['points']for r in J[frame]['objects']if r['index']==i)
def moved(ps,d):return[[x+d,y]for x,y in ps]
newRamp=geom(5,181);rp=Polygon(moved(newRamp,dx));xmin,ymin,xmax,ymax=rp.bounds;out['ramps'].append({'key':'2F-new-ramp','floor':'2F','thickness':120,'lower':4800,'upper':5400,'outer':[[x,y,4800+(x-xmin)*600/(xmax-xmin)]for x,y in rp.exterior.coords],'slope':.1,'source_index':181})
for floor,fi,lo,hi,z0,z1,d in [('GF',0,278,279,-4500,-3100,0),('2F',1,287,286,4800,5400,dx)]:
 a=Polygon(moved(geom(fi,lo),d));b=Polygon(moved(geom(fi,hi),d));shared=a.boundary.intersection(b.boundary.buffer(.1,cap_style=2,join_style=2));mouths=[]
 if floor=='GF':mouths=[Polygon(c['outer'],c['holes'])for key in ['GF-wide','GF-L']for c in S['assemblies'][key]['cells']]
 else:mouths=[rp,Polygon(moved(geom(5,80),dx))]+[Polygon(moved(geom(5,i),dx))for i in [77,78,79,81,82,83]]
 shared=shared.difference(unary_union(mouths).buffer(.1))
 def lines(g):return[g]if g.geom_type=='LineString'else[q for x in getattr(g,'geoms',[])for q in lines(x)]
 strips=[];length=0
 for l in lines(shared):
  if l.length<1:continue
  p=l.buffer(120,single_sided=True,join_style=2);q=l.buffer(-120,single_sided=True,join_style=2);r=max([p,q],key=lambda g:g.intersection(b).area).intersection(b)
  if r.area>1:strips.append(r);length+=l.length
 wall=unary_union(strips);polys=[wall]if wall.geom_type=='Polygon'else list(wall.geoms);out['walls'][floor]={'bottom':z0,'top':z1-120,'thickness':120,'shared_length':length,'polygons':[{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}for p in polys if p.area>1]}
(W/'connection-plans.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print({k:{'parts':len(a['polygons']),'length':a['shared_length'],'range':[a['bottom'],a['top']]}for k,a in out['walls'].items()})
