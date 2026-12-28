import json,math,importlib.util
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import set_precision
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).parent;J=json.load(open(W/'grandstairs-lines.json'))['3F'];O=np.array(J[81]['points'][0]);U=np.array(J[81]['points'][-1])-O;U/=np.linalg.norm(U);V=np.array([U[1],-U[0]]);y0=J[73]['points'][0][1];y1=J[62]['points'][0][1]
def xy(s,t):return[s,t]
def uv(p):
 ss=float(np.dot(np.array(p)-O,U));tt=float(np.dot(np.array(p)-O,V));nearest=round(tt/300)*300
 if abs(tt-nearest)<.01:tt=nearest
 return[ss,tt]
def atY(y,t):return(y-O[1]-V[1]*t)/U[1]
def pol(ps):return set_precision(Polygon(ps),.001)
def polys(g):
 if g.is_empty:return[]
 if g.geom_type=='Polygon':return[g]
 return[p for q in getattr(g,"geoms",[]) for p in polys(q)]
def ser(p):return{'outer':list(p.exterior.coords),'holes':[list(q.coords)for q in p.interiors]}
outer=[uv(p)for p in json.load(open(W/'stair-regions.json'))['outer']];foot=pol(outer);cells=[]
lo={-4500:425.213,-4200:425.213,-3900:425.213,-3600:425.213,-3300:697.654,-3000:697.654,-2700:697.654,-2400:2297.654,-2100:2297.654,-1800:2297.654,-1500:1242.537,-1200:1242.537,-900:1242.537,-600:1514.978,-300:1514.978,0:1514.978,300:2314.978,600:2314.978,900:2314.978,1200:2059.862,1500:3445.46,1800:3222.831,2100:3000.201,2400:2777.572,2700:2554.942,3000:2332.313}
hi={-4500:21049.038,-4200:21049.038,-3900:21049.038,-3600:21321.479,-3300:21049.038,-3000:21049.038,-2700:21593.92,-2400:21593.92,-2100:21593.92,-1800:21866.361,-1500:21123.356,-1200:21123.356,-900:22138.803,-600:22138.803,-300:22138.803,0:22411.244,300:22411.244,600:22411.244,900:22411.244,1200:22683.685,1500:21842.983,1800:22065.612,2100:22288.242,2400:22510.871,2700:22733.501,3000:22956.13}
# Replace all approximate summaries above with exact CAD inner endpoints where represented.
for t in lo:
 if t==-4500:continue
 candidates=[]
 for i,r in enumerate(J):
  a,b=map(uv,[r['points'][0],r['points'][-1]])
  if abs(a[1]-t)<.01 and abs(b[1]-t)<.01 and r['length']<3500:
   aa,bb=sorted([a[0],b[0]]);candidates.append((aa,bb,i))
 lower=[q for q in candidates if q[1]<6000];upper=[q for q in candidates if q[0]>19000]
 if lower:lo[t]=max(q[1]for q in lower)
 if upper:hi[t]=min(q[0]for q in upper)
for i,t in enumerate(range(-4500,3000,300)):
 z=8600-i*152;tn=t+300
 for side,inside,Y in [('south',lo,y0),('north',hi,y1)]:
  pp=pol([xy(atY(Y,t),t),xy(atY(Y,tn),tn),xy(inside[tn],tn),xy(inside[t],t)]).intersection(foot)
  cells.append({'role':'walking-'+side,'index':i,'top':z,'polygons':[ser(p)for p in polys(pp)]})
# Source fan edges turn the last six small steps towards the playground.
for side,indices in [('south',[85,84,69,68,67,65]),('north',[87,86,72,71,70,66])]:
 for k,(a,b)in enumerate(zip(indices,indices[1:])):
  pa=[uv(p)for p in J[a]['points']];pb=[uv(p)for p in J[b]['points']];pp=pol([pa[0],pa[-1],pb[-1],pb[0]]).intersection(foot)
  cells.append({'role':'fan-'+side,'index':20+k,'top':5560-k*152,'polygons':[ser(p)for p in polys(pp)]})
walk=unary_union([Polygon(p['outer'],p['holes'])for c in cells for p in c['polygons']]);seat=[]
for k,t in enumerate(range(-4500,0,900)):
 stripe=pol([xy(-5000,t),xy(30000,t),xy(30000,t+900),xy(-5000,t+900)]);p=foot.intersection(stripe).difference(walk);z=7992-k*456;seat.append({'role':'seating','index':k,'top':z,'polygons':[ser(q)for q in polys(p)]})
seats=unary_union([Polygon(p['outer'],p['holes'])for c in seat for p in c['polygons']]);stage=foot.difference(unary_union([walk,seats]));cells+=seat;cells.append({'role':'stage','top':5712,'polygons':[ser(p)for p in polys(stage)]})
# One 300mm entry tread connects the six large seating risers to the existing 3F platform.
entry=pol([xy(lo[-4500],-4800),xy(hi[-4500],-4800),xy(hi[-4500],-4500),xy(lo[-4500],-4500)]);cells.append({'role':'upper-entry','top':8448,'polygons':[ser(entry)]});foot=pol([outer[0],xy(lo[-4500],-4500),xy(lo[-4500],-4800),xy(hi[-4500],-4800),xy(hi[-4500],-4500)]+outer[1:])
# Resolve touching/overlapping tread regions by actual top elevation; higher occupied material wins.
remaining=foot;resolved=[]
for z in sorted({c['top']for c in cells},reverse=True):
 p=unary_union([Polygon(p['outer'],p['holes'])for c in cells if c['top']==z for p in c['polygons']]).intersection(remaining);resolved.append({'top':z,'polygons':[ser(q)for q in polys(p)]});remaining=remaining.difference(p)
assert remaining.area<.01,remaining.area
sp=importlib.util.spec_from_file_location('planner','/.codex/skills/rhino-planar-solids/scripts/plan_stages.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);heights=[4500]+sorted(c['top']for c in resolved);heights=sorted(set(heights));levels=[]
for a,b in zip(heights,heights[1:]):
 p=foot if a==4500 else unary_union([Polygon(p['outer'],p['holes'])for c in resolved if c['top']>=b for p in c['polygons']]);levels.append({'z0':a,'z1':b,'polygons':[ser(q)for q in polys(p)]})
component=m.plan_stages(levels);ox,oy=foot.bounds[:2]
for lv in component['levels']+component['caps']:
 for p in lv['polygons']:
  p['outer']=[[x-ox,y-oy]for x,y in p['outer']];p['holes']=[[[x-ox,y-oy]for x,y in h]for h in p['holes']]
json.dump({'coordinate_system':'UV; world transform O+U*s+V*t','basis':{'O':O.tolist(),'U':U.tolist(),'V':V.tolist(),'lo':lo,'hi':hi,'y0':y0,'y1':y1},'origin':[ox,oy,0],'component':component,'tread_regions':resolved,'cells':cells,'footprint':[ser(p)for p in polys(foot)],'stage_z':5712,'riser':152,'big_riser':456,'top':8600,'bottom':4800,'entry_tread':{'depth':300,'top':8448,'basis':'25 small rises; 6 large seat rises x3 +6 stage access rises +1 upper connection rise'}},open(W/'grand-plan.json','w'),ensure_ascii=False)
fig,ax=plt.subplots(figsize=(10,11))
for c in resolved:
 for p in c['polygons']:
  q=Polygon(p['outer'],p['holes']);ax.fill(*q.exterior.xy,color=plt.cm.viridis((c['top']-4800)/3800));cc=q.representative_point()
  if q.area>1e6:ax.text(cc.x,cc.y,str(c['top']),fontsize=7)
for r in J:
 pp=[uv(p)for p in r['points']];ax.plot([p[0]for p in pp],[p[1]for p in pp],c='black',lw=.3)
ax.set_aspect('equal');fig.savefig(W/'grand-elevations.png',dpi=150);print('tread levels',len(resolved),'area',foot.area/1e6,'stagearea',stage.area/1e6,'volume',component['expected_volume']/1e9)
