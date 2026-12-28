import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import LineString,Polygon,box
from shapely.ops import unary_union
r='artifacts/south-newcad-20261105/';fig,axs=plt.subplots(2,3,figsize=(18,12));report={}
for f,ax in zip(['1F','2F','3F','4F','5F','6F'],axs.flat):
 s=json.load(open(r+f+'-source.json'));p=json.load(open(r+f+'-plan.json'));bs=box(79000,86500,102500,104500);groups=[]
 for j,g in enumerate(s['door_groups']):
  ls=unary_union([LineString(c['points']) for c in g['curves']]);
  if bs.covers(ls):
   groups.append({'i':j,'bounds':ls.bounds,'curves':len(g['curves']),'arcs':sum('arc'in c for c in g['curves'])})
   for c in g['curves']:ax.plot(*zip(*c['points']),color='orange',lw=.6)
   cc=ls.centroid;ax.text(cc.x,cc.y,str(j),fontsize=6)
 for a in s['items']:
  if a['role'] in ['wall','window_raw','door_raw']:
   l=LineString(a['points']);
   if l.intersects(bs):ax.plot(*l.xy,color={'wall':'gray','window_raw':'cyan','door_raw':'red'}[a['role']],lw=.5)
 for l in p['doors']:
  q=LineString(l)
  if bs.covers(q):ax.plot(*q.xy,color='blue',lw=2)
 for w in p['windows']:
  q=Polygon(w['outer'])
  if bs.covers(q):ax.plot(*q.exterior.xy,color='cyan',lw=2)
 ax.set_xlim(79000,102500);ax.set_ylim(86500,104500);ax.set_aspect('equal');ax.set_title(f)
 report[f]=groups
json.dump(report,open('artifacts/south-rev4-20261105/door-source-groups.json','w'),indent=2)
fig.savefig('artifacts/south-rev4-20261105/dorm-plans.png',dpi=160)
print(json.dumps(report))
