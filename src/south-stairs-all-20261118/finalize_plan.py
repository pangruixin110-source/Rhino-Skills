import json,math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,MultiPoint,shape
from shapely.ops import unary_union
R=Path(__file__).resolve().parent;O=R.parent/'south-stairs-20261118';D=json.load(open(R/'all-plan-draft.json'));A=D['assemblies'];cs=json.load(open(O/'stair-clusters-draft.json'));cs={(c['floor'],c['cluster']):c for c in cs};F=json.load(open(O/'flights-draft.json'))
def ser(p):return {'outer':list(p.exterior.coords),'holes':[list(h.coords)for h in p.interiors]}
def fromF(v):
 ar=np.array(v['lines']);u=np.array(v['u']);n=np.array(v['n']);q=ar.mean(axis=1)@n;w=ar.reshape(-1,2)@u;return {'u':u.tolist(),'n':n.tolist(),'w0':float(w.min()),'w1':float(w.max()),'q0':float(q.min()),'q1':float(q.max()),'N':v['line_count'],'step':v['spacing'],'observed':v['line_count'],'sign':1}
def poly(r):
 u=np.array(r['u']);n=np.array(r['n']);return Polygon([u*w+n*q for w,q in [(r['w0'],r['q0']),(r['w1'],r['q0']),(r['w1'],r['q1']),(r['w0'],r['q1'])]])
def refit(a):
 a['N']=sum(r['N']for r in a['runs']);a['height']=a['N']*150 if a['local']else D['floor_z'][a['hi']]-D['floor_z'][a['lo']];a['riser']=a['height']/a['N'];a['z']=D['floor_z'][a['lo']]-a['height']if a['local']else D['floor_z'][a['lo']];a['hole']=ser(unary_union([poly(r)for r in a['runs']]+[Polygon(l['polygon']['outer'])for l in a['landings']]).convex_hull)
# L stair, counted as 8 + 17 risers; retain both perpendicular flights.
a=next(a for a in A if a['key']=='BG02');v=[v for v in F if v['floor']=='GF'and v['cluster']==2];a['runs']=[fromF(next(x for x in v if x['line_count']==8)),fromF(next(x for x in v if x['line_count']==17))]
for r in a['runs']:r['sign']=-1
a['landings']=[{'after':0,'polygon':ser(Polygon([(75797.834868,77266.772927),(77797.834868,77266.772927),(77797.834868,79266.803294),(75797.834868,79266.803294)]))}];refit(a)
# Straight two-flight stair with a 1200mm intermediate landing.
a=next(a for a in A if a['key']=='LOCAL-1F-2');v=[fromF(v)for v in F if v['floor']=='1F'and v['cluster']==2];v.sort(key=lambda r:r['q0']);a['runs']=v;u=np.array(v[0]['u']);n=np.array(v[0]['n']);a['landings']=[{'after':0,'polygon':ser(Polygon([u*w+n*q for w,q in [(v[0]['w0'],v[0]['q1']),(v[0]['w1'],v[0]['q1']),(v[1]['w1'],v[1]['q0']),(v[1]['w0'],v[1]['q0'])]]))}];refit(a)
# 2F arrival plan conceals six risers of the first straight flight.
a=next(a for a in A if a['key']=='1201');v=[fromF(v)for v in F if v['floor']=='2F'and v['cluster']==0];v.sort(key=lambda r:r['q0']);
for r in v:r['N']=17;r['q1']=r['q0']+16*r['step']
a['runs']=v;u=np.array(v[0]['u']);n=np.array(v[0]['n']);a['landings']=[{'after':0,'polygon':ser(Polygon([u*w+n*q for w,q in [(v[0]['w0'],v[0]['q1']),(v[0]['w1'],v[0]['q1']),(v[1]['w1'],v[1]['q0']),(v[1]['w0'],v[1]['q0'])]]))}];refit(a)
# Rotated U: the two flights contain 10 and 9 risers.
a=next(a for a in A if a['key']=='G105');vv=[fromF(v)for v in F if v['floor']=='1F'and v['cluster']==14];vv.sort(key=lambda r:r['w0']);
for r,old in zip(vv,a['runs']):r['sign']=old['sign']
a['runs']=vv;refit(a)
# Seating/bleacher rows with alternating full-width and aisle-width lines are ONE flight.
for key,fl,k in [('2301','3F',2),('LOCAL-3F-3','3F',3)]:
 a=next(a for a in A if a['key']==key);c=cs[(fl,k)];lines=[[p[0],p[-1]]for p in c['points'][:13]];vec=np.array(lines[1][1])-np.array(lines[1][0]);u=vec/np.linalg.norm(vec);n=np.array([-u[1],u[0]]);lines.sort(key=lambda p:float(np.mean(p,axis=0)@n));a['variable_rungs']=lines;a['runs']=[];a['landings']=[];a['N']=13;a['height']=1950 if a['local']else D['floor_z'][a['hi']]-D['floor_z'][a['lo']];a['riser']=a['height']/13;a['z']=D['floor_z'][fl]-1950 if a['local']else D['floor_z'][a['lo']];a['hole']=ser(MultiPoint([p for l in lines for p in l]).convex_hull)
# Region choices use closed wall/door enclosures, not stair bounding boxes.
selections={'LOCAL-GF-5':('GF',3),'LOCAL-1F-2':('1',21),'LOCAL-1F-4':('1',3),'LOCAL-1F-5':('1',3),'LOCAL-1F-6':('1',0),'LOCAL-1F-7':('1',0),'LOCAL-1F-8':('1',16),'LOCAL-1F-21':('1',6)}
drops=[]
for a in A:
 if not a['local']:continue
 a['drop_enabled']=a['key']!='LOCAL-3F-3'
 if not a['drop_enabled']:a['drop_exception']='User explicitly requested stair only; no slab lowering at the open-ended 3F corridor';continue
 fl,i=selections[a['key']];row=json.load(open(O/('rooms'+fl+'.json')))[i];p=shape(row['polygon']);a['drop_polygon']=ser(p);a['drop_room_index']=i;cent=np.array(p.centroid.coords[0]);runs=a['runs'];n=np.array(runs[0]['n']);q=float(cent@n);qlo=min(r['q0']for r in runs);qhi=max(r['q1']for r in runs)
 if abs(q-qhi)<abs(q-qlo):
  a['runs']=list(reversed(runs))
  for rr in a['runs']:rr['sign']=-1
  for l in a['landings']:l['after']=len(a['runs'])-2-l['after']
 drops.append({'floor':a['lo'],'height':a['height'],'polygon':a['drop_polygon'],'keys':[a['key']]})
# Merge identical room operations shared by multiple entrance stairs.
merged=[]
for d in drops:
 p=Polygon(d['polygon']['outer']);m=next((m for m in merged if m['floor']==d['floor']and abs(m['height']-d['height'])<.01 and Polygon(m['polygon']['outer']).symmetric_difference(p).area<1),None)
 if m:m['keys']+=d['keys']
 else:merged.append(d)
# The 3F->4F north square-well stair uses the verified 5F type at the same XY location.
D.update(assemblies=A,drops=merged,special_copies=[{'core':'N02','from_lo':'4F','from_hi':'5F','lo':'3F','hi':'4F','translation_z':-3600}],exceptions=[{'floor':'3F','group':3,'action':'stair only, no slab lowering','authority':'explicit user reply'}]);json.dump(D,open(R/'all-plan-final.json','w'),ensure_ascii=False,indent=2);print('assemblies',len(A),'special',1,'closed drop regions',len(merged));print([(a['key'],a['N'],round(a['riser'],2))for a in A])
