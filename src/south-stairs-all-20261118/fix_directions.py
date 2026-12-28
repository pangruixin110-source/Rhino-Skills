import json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parent;O=R.parent/'south-stairs-20261118';D=json.load(open(R/'all-plan-final.json'));C=json.load(open(O/'stair-clusters-draft.json'));F=json.load(open(O/'flights-draft.json'))
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
def poly(r):
 u=np.array(r['u']);n=np.array(r['n']);return Polygon([u*w+n*q for w,q in [(r['w0'],r['q0']),(r['w1'],r['q0']),(r['w1'],r['q1']),(r['w0'],r['q1'])]])
def conv(v):
 ar=np.array(v['lines']);u=np.array(v['u']);n=np.array(v['n']);q=ar.mean(axis=1)@n;w=ar.reshape(-1,2)@u;return {'u':u.tolist(),'n':n.tolist(),'w0':float(w.min()),'w1':float(w.max()),'q0':float(q.min()),'q1':float(q.max()),'N':v['line_count'],'step':v['spacing'],'observed':v['line_count'],'sign':1}
changes=[]
for a in D['assemblies']:
 if a['key']in ['BG01','G107']:
  fl,k=('GF',1)if a['key']=='BG01'else('1F',18);v=[conv(x)for x in F if x['floor']==fl and x['cluster']==k];v.sort(key=lambda x:x['w0']);assert len(v)==2
  for r,old in zip(v,a['runs']):r['sign']=old['sign']
  a['runs']=v;a['N']=sum(r['N']for r in v);a['riser']=a['height']/a['N']
 if a['local']or len(a['runs'])!=2 or a['key']=='BG02':continue
 r0,r1=a['runs'];reverse=False;isU=abs((r0['w0']+r0['w1']-r1['w0']-r1['w1'])/2)>200
 if isU:
  ratios=[r.get('observed',r['N'])/r['N']for r in a['runs']]
  if min(ratios)<.9 and abs(ratios[0]-ratios[1])>.1:reverse=ratios[1]<ratios[0]
  elif a['source_floor']!=a['lo']:
   p=Polygon(a['hole']['outer']);cands=[c for c in C if c['floor']==a['lo']and p.intersection(box(*c['bbox'])).area>1]
   if cands:
    c=max(cands,key=lambda c:p.intersection(box(*c['bbox'])).area/max(1,box(*c['bbox']).area));pt=Point((c['bbox'][0]+c['bbox'][2])/2,(c['bbox'][1]+c['bbox'][3])/2);ds=[poly(r).distance(pt)for r in a['runs']];reverse=ds[1]+100<ds[0]
 else:
  if a['key']in ['1201','1202','2304']:reverse=True
 if reverse:
  a['runs'].reverse()
  for r in a['runs']:r['sign']=-r.get('sign',1)
  changes.append(a['key'])
 a['hole']=ser(unary_union([poly(r)for r in a['runs']]+[Polygon(l['polygon']['outer'])for l in a['landings']]).convex_hull)
D['direction_review']={'reversed_for_upflight_partial_plan':changes,'counts_recounted':['BG01','G107'],'phase5_reflections':{'N01':'X','NW01':'Y','S01':'Y'},'phase5_W01_rebuild':True};json.dump(D,open(R/'all-plan-final.json','w'),ensure_ascii=False,indent=2);print(changes)
