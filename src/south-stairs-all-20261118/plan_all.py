import json,math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,MultiPoint,LineString,box,mapping,shape
from shapely.ops import unary_union
from shapely import make_valid
R=Path(__file__).resolve().parent;old=R.parent/'south-stairs-20261118';cs=json.load(open(old/'stair-clusters-draft.json'));cs={(c['floor'],c['cluster']):c for c in cs};Z={'B1':-8300,'GF':-4500,'1F':0,'2F':4800,'3F':8600,'4F':12200,'5F':15800,'6F':19400,'RF':23000}
def parts(g):return [g]if g.geom_type=='Polygon'else[x for x in getattr(g,'geoms',[])if x.geom_type=='Polygon']
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
def rawruns(c):
 lines=[]
 for index,pts in enumerate(c['points']):
  a=np.array(pts[0]);b=np.array(pts[-1]);v=b-a;L=np.linalg.norm(v)
  if not 600<=L<=16000:continue
  u=v/L
  if u[0]<-.001 or(abs(u[0])<.001 and u[1]<0):u=-u
  n=np.array([-u[1],u[0]]);ar=np.array(pts)
  if max(abs((ar-a)@n))>1:continue
  lines.append({'a':a,'b':b,'L':L,'u':u,'n':n,'index':index})
 orient=[]
 for l in lines:
  g=next((g for g in orient if abs(float(np.linalg.det(np.stack([g[0]['u'],l['u']]))))<.003),None)
  if g is None:orient.append([l])
  else:g.append(l)
 if not orient:return []
 dominant=max(orient,key=lambda g:len(g));u=dominant[0]['u'];n=dominant[0]['n'];bands=[]
 for l in dominant:
  mid=(l['a']+l['b'])/2;w=float(mid@u);q=float(mid@n)
  g=next((g for g in bands if abs(g['w']-w)<max(80,min(g['width'],l['L'])*.10)and abs(g['width']-l['L'])<max(300,g['width']*.30)),None)
  item=(q,l)
  if g is None:bands.append({'w':w,'width':l['L'],'lines':[item]})
  else:g['lines'].append(item)
 bands=[b for b in bands if len({round(q,1)for q,l in b['lines']})>=3]
 if not bands:return []
 # Prefer repeated actual treads to long frame/rail boundaries.
 maxcount=max(len(b['lines'])for b in bands);bands=[b for b in bands if len(b['lines'])>=min(3,maxcount)]
 ans=[]
 for b in bands:
  rows={round(q,1):l for q,l in b['lines']};keys=sorted(rows);groups=[];run=[]
  for q in keys:
   if run and q-run[-1]>1500:groups.append(run);run=[]
   run.append(q)
  if run:groups.append(run)
  for run in groups:
   if len(run)<3:continue
   dif=np.diff(run);spacing=float(np.median([x for x in dif if 150<x<1400]))if any(150<x<1400 for x in dif)else 0
   if spacing<150 or spacing>1400:continue
   N=round((run[-1]-run[0])/spacing)+1
   if not 3<=N<=50:continue
   width=float(np.median([rows[q]['L']for q in run]));w0=b['w']-width/2;w1=b['w']+width/2
   ans.append({'u':u.tolist(),'n':n.tolist(),'w0':w0,'w1':w1,'q0':run[0],'q1':run[-1],'N':N,'step':spacing,'observed':len(run),'source_indices':[rows[q]['index']for q in run]})
 return ans

def footprint(a):
 u=np.array(a['u']);n=np.array(a['n']);return Polygon([u*w+n*q for w,q in [(a['w0'],a['q0']),(a['w1'],a['q0']),(a['w1'],a['q1']),(a['w0'],a['q1'])]])

def assembly(fl,k,lo,hi,sub=None,key=None,choose=None):
 c=dict(cs[(fl,k)]);c['points']=[p for i,p in enumerate(c['points'])if sub is None or i in sub];runs=rawruns(c)
 if not runs:raise ValueError('No runs '+str((fl,k,lo,hi)))
 if choose=='longest2':runs=sorted(runs,key=lambda x:x['N'],reverse=True)[:2]
 # With three parallel flights choose the pair whose plan overlaps the relevant neighboring half-plan.
 if choose=='lower2':runs=sorted(runs,key=lambda x:x['w0'])[:2]
 if choose=='upper2':runs=sorted(runs,key=lambda x:x['w0'])[-2:]
 runs=sorted(runs,key=lambda a:(a['w0'],a['q0']))
 # Merge U flight fragments across the drawing's break-line gap.
 if len(runs)>2:
  kept=[]
  for a in runs:
   b=next((b for b in kept if abs(a['w0']-b['w0'])<100 and abs(a['w1']-b['w1'])<100),None)
   if b:
    b['q0']=min(b['q0'],a['q0']);b['q1']=max(b['q1'],a['q1']);b['N']=round((b['q1']-b['q0'])/b['step'])+1
   else:kept.append(a.copy())
  runs=kept
 if len(runs)>2:runs=sorted(runs,key=lambda a:a['N'],reverse=True)[:2];runs.sort(key=lambda a:a['w0'])
 u=np.array(runs[0]['u']);n=np.array(runs[0]['n']);pts=np.array([p for ps in c['points']for p in ps]);qr=pts@n;lands=[]
 if len(runs)==2 and abs(runs[0]['w0']-runs[1]['w0'])>200:
  # Infer the missing treads hidden by the conventional break symbol from the opposite complete flight.
  big=max(runs,key=lambda a:a['N']);small=min(runs,key=lambda a:a['N'])
  if small['N']<big['N']*.65:
   center=(small['q0']+small['q1'])/2;start=big['q0'];end=big['q1'];small['q0']=start;small['q1']=end;small['N']=big['N'];small['step']=big['step']
  low=min(a['q0']for a in runs);high=max(a['q1']for a in runs);marginlo=low-float(qr.min());marginhi=float(qr.max())-high;endmin=marginlo>marginhi
  qplat=float(qr.min())if endmin else float(qr.max());qedge=low if endmin else high
  if abs(qplat-qedge)<200:qplat=qedge+(-1 if endmin else 1)*max(a['w1']-a['w0']for a in runs)
  w0=min(a['w0']for a in runs);w1=max(a['w1']for a in runs);p=Polygon([u*w+n*q for w,q in [(w0,qedge),(w1,qedge),(w1,qplat),(w0,qplat)]]);lands=[{'polygon':ser(p),'after':0}]
  runs[0]['sign']=-1 if endmin else 1;runs[1]['sign']=1 if endmin else -1
 elif len(runs)==2:
  runs.sort(key=lambda a:a['q0']);a,b=runs;loq=a['q1'];hiq=b['q0'];p=Polygon([u*w+n*q for w,q in [(a['w0'],loq),(a['w1'],loq),(b['w1'],hiq),(b['w0'],hiq)]]);lands=[{'polygon':ser(p),'after':0}]
  for a in runs:a['sign']=1
 else:runs[0]['sign']=1
 N=sum(a['N']for a in runs);height=Z[hi]-Z[lo]if hi else N*150;z=Z[lo]if hi else Z[lo]-height;h=height/N
 polys=[footprint(a)for a in runs]+[Polygon(a['polygon']['outer'])for a in lands];hole=unary_union(polys).convex_hull
 out={'key':key or f'{fl}-{k}-{lo}-{hi or "local"}','source_floor':fl,'source_group':k,'lo':lo,'hi':hi,'z':z,'height':height,'riser':h,'N':N,'runs':runs,'landings':lands,'hole':ser(hole),'local':hi is None};return out

specs=[('GF',1,'B1','GF',None,'BG01','longest2'),('GF',2,'B1','GF',None,'BG02','longest2'),('GF',3,'B1','GF',None,'BG03','lower2'),('GF',4,'B1','GF',None,'BG04','longest2'),
('1F',0,'GF','1F',None,'G101',None),('1F',1,'GF','1F',None,'G102',None),('1F',10,'GF','1F',None,'G103',None),('1F',11,'GF','1F',None,'G104',None),('1F',14,'GF','1F',None,'G105',None),('GF',3,'GF','1F',None,'G106','upper2'),('1F',18,'GF','1F',None,'G107',None),('1F',19,'GF','1F',None,'G108',None),
('2F',0,'1F','2F',None,'1201',None),('2F',2,'1F','2F',None,'1202',None),('2F',3,'1F','2F',None,'1203',None),('2F',4,'1F','2F',None,'1204',None),('2F',6,'1F','2F',list(range(40)),'1205',None),('2F',6,'1F','2F',list(range(40,87)),'1206',None),('2F',7,'1F','2F',None,'1207',None),('2F',10,'1F','2F',None,'1208',None),('2F',11,'1F','2F',None,'1209',None),
('3F',2,'2F','3F',None,'2301',None),('3F',9,'2F','3F',None,'2302',None),('3F',1,'2F','3F',None,'2303',None),('3F',0,'2F','3F',None,'2304',None),('2F',6,'2F','3F',list(range(40)),'2305',None),('3F',6,'2F','3F',list(range(45)),'2306',None),('3F',5,'2F','3F',None,'2307',None),('3F',7,'2F','3F',None,'2308',None),
('4F',0,'3F','4F',None,'3401',None),('4F',1,'3F','4F',None,'3402',None),('4F',2,'3F','4F',list(range(46)),'3403',None),('4F',3,'3F','4F',None,'3404',None),('4F',4,'3F','4F',None,'3405',None),('4F',5,'3F','4F',None,'3406',None)]
A=[];errors=[]
for sp in specs:
 try:A.append(assembly(*sp))
 except Exception as e:errors.append([list(sp[:4]),str(e)])
for fl,k in [('GF',5),('1F',2),('1F',4),('1F',5),('1F',6),('1F',7),('1F',8),('1F',21),('3F',3)]:
 try:A.append(assembly(fl,k,fl,None,key=f'LOCAL-{fl}-{k}'))
 except Exception as e:errors.append([[fl,k],str(e)])
json.dump({'assemblies':A,'errors':errors,'floor_z':Z},open(R/'all-plan-draft.json','w'),ensure_ascii=False,indent=2);print('assemblies',len(A),'errors',errors);print([(a['key'],a['N'],round(a['riser'],2),len(a['runs']))for a in A])
