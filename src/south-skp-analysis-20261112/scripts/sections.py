import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from pathlib import Path
r=Path('.//artifacts/south-skp-analysis-20261112');rel=json.load(open(r/'relationships.json'));world={};meta={}
for label in ['facade','main']:
 items=json.load(open(r/(label+'-meshes.json')) )['instances'];z=np.load(r/(label+'-geometries.npz'));ls=[]
 for x in items:
  k=x['geometry_index'];xf=np.array(x['world_transform_inches']);v=(z['v'+str(k)]@xf[:3,:3].T+xf[:3,3])*25.4;ls.append((v,z['f'+str(k)]))
 world[label]=ls;meta[label]=items
fig,axs=plt.subplots(1,3,figsize=(16,7),layout='constrained');cases=[]
for ax,idx in zip(axs,[161,756,1793]):
 row=next(x for x in rel if x['facade_inventory_index']==idx);pair=row['nearest_pair'];p=np.array(pair['point_mm']);q=np.array(pair['closest_point_mm']);u=q-p;u[2]=0
 if np.linalg.norm(u)<1e-3:u=np.array([1.,0,0])
 u/=np.linalg.norm(u);normal=np.cross(u,[0,0,1]);span=1800
 def section(v,f):
  vs=v-p;d=vs@normal;tri=v[f];dt=d[f];mask=(dt.min(1)<=1e-5)&(dt.max(1)>=-1e-5);out=[]
  for t,ds in zip(tri[mask],dt[mask]):
   points=[]
   for a,b in [(0,1),(1,2),(2,0)]:
    if abs(ds[a])<1e-5:points.append(t[a])
    if ds[a]*ds[b]<0:points.append(t[a]+(t[b]-t[a])*ds[a]/(ds[a]-ds[b]))
   if len(points)>=2:
    pts=np.unique(np.round(points,5),axis=0)
    if len(pts)>=2:
     pp=pts-p;xy=np.column_stack([pp@u,pp[:,2]]);out.append(xy[[0,-1]])
  return out
 for label,col,lw in [('main','#727b89',1),('facade','#df643d',1.6)]:
  seg=[]
  if label=='facade':ii=[row['facade_mesh_index']]
  else:ii=[j for j,(v,f) in enumerate(world[label]) if np.all(v.max(0)>=p-span*1.5) and np.all(v.min(0)<=p+span*1.5)]
  for j in ii:seg.extend(section(*world[label][j]))
  ax.add_collection(LineCollection(seg,colors=col,linewidths=lw,label='Main (site excluded)' if label=='main' else 'Facade selected part'))
 pp=q-p;ax.plot([0,pp@u],[0,pp[2]],'k--',lw=1);ax.scatter([0,pp@u],[0,pp[2]],c=['#df643d','#727b89'],s=24,zorder=5)
 ax.set(xlim=(-900,1800),ylim=(-1200,1500),xlabel='Horizontal section coordinate (mm)',ylabel='Z relative to sample (mm)',title=f"Facade ID {idx}\nSample-to-main: {pair['distance_mm']:.2f} mm");ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend(fontsize=8,loc='lower left')
 cases.append({'facade_inventory_index':idx,'facade_path':row['facade_path'],'main_path':pair['main_path'],'distance_mm':pair['distance_mm'],'section_origin_mm':p.tolist(),'section_horizontal_axis':u.tolist(),'section_normal':normal.tolist(),'note':'Exact triangle-plane sections through a measured source sample pair; no connector geometry inferred.'})
fig.suptitle('Source geometry sections | orange: facade, grey: nearby main | finite sampling, not structural verification',fontsize=13);fig.savefig(r/'04-典型接合剖面.png',dpi=170);json.dump(cases,open(r/'section-cases.json','w'),indent=2)
