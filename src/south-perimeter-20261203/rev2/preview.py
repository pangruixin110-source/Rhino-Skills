from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties
import rhino3dm as r
w=Path('rev2')
p=json.loads((w/'publication.json').read_text())
qa=json.loads((w/'qa.json').read_text())
f=r.File3dm.Read(p['path'])
objects={str(o.Attributes.Id):o for o in f.Objects}
g=objects[qa['mesh']].Geometry
fp=FontProperties(fname='/System/Library/Fonts/Supplemental/Songti.ttc')
fig,axs=plt.subplots(2,1,figsize=(11,4.9),layout='constrained')
for ax,side,indices in zip(axs,['南侧','北侧'],[[0,1,2],[5,6,7,8]]):
    for i in indices:
        face=g.Faces[i].DuplicateFace(False)
        coords=[v.Location for v in face.Vertices]
        x=[p.X/1000 for p in coords];z=[p.Z/1000 for p in coords]
        ax.add_patch(Rectangle((min(x),min(z)),max(x)-min(x),max(z)-min(z),facecolor='#e6eaee',edgecolor='#86939d',linewidth=1.1))
    for key,row in qa['ids'].items():
        if row['side']!=side:continue
        c=objects[key].Geometry
        a,b=c.PointAtStart,c.PointAtEnd
        ax.plot([a.X/1000,b.X/1000],[a.Z/1000,b.Z/1000],color='#2175a5',linewidth=1.7)
    ax.set_title(f'{side}铝拉网立面投影',fontproperties=fp,loc='left')
    ax.set_aspect('equal')
    ax.set(xlim=(77,135),ylim=(3,11),ylabel='Z (m)')
    ax.spines[['right','top']].set_visible(False)
axs[-1].set_xlabel('X (m)')
fig.savefig(w/'南北铝拉网分隔.png',dpi=160)
