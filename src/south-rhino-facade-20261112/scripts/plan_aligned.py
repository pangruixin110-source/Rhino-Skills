import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
r=Path('.//artifacts/south-rhino-facade-20261112');src=r.parent/'south-skp-analysis-20261112';fig,axs=plt.subplots(1,2,figsize=(15,8));a=.020524976;rot=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
for label,col in [('main','gray'),('facade','red')]:
 z=np.load(src/(label+'-geometries.npz'));items=json.load(open(src/(label+'-meshes.json')))['instances'];vs=[]
 for x in items:
  xf=np.array(x['world_transform_inches']);p=(z['v'+str(x['geometry_index'])]@xf[:3,:3].T+xf[:3,3])*25.4;vs.append(p)
 p=np.vstack(vs);t=np.array([2819818.2258898406,87655.80875402417]);xy=p[:,:2]@rot.T+t;axs[0].scatter(xy[::10,0],xy[::10,1],s=.1,c=col)
rows=json.load(open(r/'baseline.json'))
for x in rows:
 if x['floor']=='1F' and x['role'] in ['wall_solid','column_solid','window_plane']:
  a,b=np.array(x['bbox']);axs[1].plot([a[0],b[0],b[0],a[0],a[0]],[a[1],a[1],b[1],b[1],a[1]],lw=.4,c='gray' if x['role']=='wall_solid' else 'blue')
for ax in axs:ax.set_aspect('equal');ax.grid(alpha=.2)
axs[0].set_title('SU de-rotated: main gray / facade red');axs[1].set_title('Rhino 1F wall bboxes and columns/windows');fig.savefig(r/'plan-aligned.png',dpi=150)
