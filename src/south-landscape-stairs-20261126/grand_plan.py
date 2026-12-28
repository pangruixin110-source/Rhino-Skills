import json,math,numpy as np
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely import set_precision
W=Path(__file__).resolve().parent;old=json.loads(Path('artifacts/south-update-20261125/grand-plan.json').read_text());J=json.loads((W/'cad-plans.json').read_text())['floors']['3F'];by={r['index']:r for r in J};B=old['basis'];O=np.array(B['O']);U=np.array(B['U']);V=np.array(B['V'])
def uv(p):
 a=float(np.dot(np.array(p)-O,U));b=float(np.dot(np.array(p)-O,V));near=round(b/300)*300
 if abs(b-near)<.01:b=near
 return[a,b]
def poly(ps):return set_precision(Polygon(ps),.001)
def polys(p):return []if p.is_empty else[p]if p.geom_type=='Polygon'else[q for g in getattr(p,'geoms',[]) for q in polys(g)]
def ser(p):return{'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
foot=poly([uv(by[31]['points'][0]),uv(by[32]['points'][-1]),uv(by[32]['points'][0]),uv(by[46]['points'][0]),uv(by[46]['points'][-1]),uv(by[51]['points'][-1]),uv(by[51]['points'][0]),uv(by[31]['points'][-1])]);cells=[]
# Exact source inner cap lines; their coordinates are constant across each three-step group.
lo=[uv(by[i]['points'][0])[0]for i in [64,63,62,61,60,59,58]];hi=[uv(by[i]['points'][0])[0]for i in [52,53,54,55,56,57,41]]
ylo=min(p[1]for p in by[31]['points']);yhi=max(p[1]for p in by[32]['points'])
def side_outer(y,t):return(y-O[1]-V[1]*t)/U[1]
for k,t in enumerate(range(-4500,1800,300)):
 group=k//3
 # 5 seat groups, then 3 stage access treads; last CAD stripe group is level stage landing.
 z=8296-k*152 if k<18 else 5712
 for side,inners,y in [('south',lo,ylo),('north',hi,yhi)]:
  inside=inners[group];p=poly([[side_outer(y,t),t],[side_outer(y,t+300),t+300],[inside,t+300],[inside,t]])
  cells.append({'role':'small-'+side,'index':k,'group':group,'top':z,'polygons':[ser(q)for q in polys(p.intersection(foot))]})
# Five lower tread bands: use exact CAD fan lines, with the stage edge continued by one interval.
for side,ids in [('south',[47,48,49,50,51]),('north',[42,43,44,45,46])]:
 lines=[[uv(p)for p in by[i]['points']]for i in ids];first=np.array(lines[0]);second=np.array(lines[1]);lines.insert(0,(2*first-second).tolist())
 for k,(a,b)in enumerate(zip(lines,lines[1:])):
  p=poly([a[0],a[1],b[1],b[0]]).intersection(foot)
  cells.append({'role':'lower-'+side,'index':k,'top':5560-k*152,'polygons':[ser(q)for q in polys(p)]})
# Partition without height-based Boolean priority: every CAD tread owns its complete strip.
walk=unary_union([Polygon(p['outer'],p['holes'])for c in cells for p in c['polygons']]);remaining=foot.difference(walk)
for k,t in enumerate(range(-4500,0,900)):
 p=remaining.intersection(box(-5000,t,30000,t+900));cells.append({'role':'seating','index':k,'top':7992-k*456,'polygons':[ser(q)for q in polys(p)]})
seat=unary_union([Polygon(p['outer'],p['holes'])for c in cells if c['role']=='seating'for p in c['polygons']]);stage=remaining.difference(seat);cells.append({'role':'stage','top':5712,'polygons':[ser(q)for q in polys(stage)]})
# Existing upper entry is necessary to connect 8600 -> 8448 -> 8296; retain its footprint.
entry=next(c for c in old['cells']if c['role']=='upper-entry');cells.append(entry)
for c in cells:
 for p in c['polygons']:assert Polygon(p['outer'],p['holes']).is_valid
# Fully disjoint primary cells. A lower flight meets the level stage landing at its actual edge.
allg=[Polygon(p['outer'],p['holes'])for c in cells for p in c['polygons']];overlap=sum(p.area for p in allg)-unary_union(allg).area
print('overlap',overlap)
# Lower transition overlaps only same-height landing? Resolve exactly by small/lower precedence, keeping whole four-sided treads.
covered=unary_union([]);out=[]
for c in cells:
 pp=unary_union([Polygon(p['outer'],p['holes'])for p in c['polygons']]).difference(covered);out.append(dict(c,polygons=[ser(p)for p in polys(pp)]));covered=covered.union(pp)
checks=[]
for k in range(5):
 small=[c['top']for c in out if c['role'].startswith('small-')and c['group']==k];seat=next(c['top']for c in out if c['role']=='seating'and c['index']==k);assert min(small)==seat;checks.append({'group':k+1,'small_lowest':min(small),'seat':seat})
(W/'grand-plan.json').write_text(json.dumps({'basis':{k:B[k]for k in ['O','U','V']},'cells':out,'footprint':[ser(p)for p in polys(covered)],'z_alignment':checks,'lo':lo,'hi':hi,'stage_z':5712,'top':8600,'bottom':4800,'riser':152,'big_riser':456},ensure_ascii=False,indent=2))
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(16,9))
for c in out:
 for p in c['polygons']:
  p=Polygon(p['outer'],p['holes']);ax.fill(*p.exterior.xy,color=plt.cm.viridis((c['top']-4800)/3800));x=p.representative_point();ax.text(x.x,x.y,str(c['top']),fontsize=5)
ax.set_aspect('equal');fig.savefig(W/'grand-level-plan.png',dpi=140)
print('cells',len(out),'alignment',checks)
