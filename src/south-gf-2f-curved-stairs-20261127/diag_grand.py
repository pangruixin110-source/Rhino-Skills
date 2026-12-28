from pathlib import Path
import json,numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union,polygonize,snap
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
w=Path(__file__).resolve().parent;j=json.loads((w/'cad-plans.json').read_text())[6];B=json.loads((w.parent/'south-stair-cad-match-20261126/cad-3F-regions.json').read_text())['basis'];o=np.array(B['O']);u=np.array(B['U']);v=np.array(B['V'])
def uv(p):d=np.array(p)-o;return[d@u,d@v]
rs=[];fig,ax=plt.subplots(figsize=(17,10));ls=[]
for r in j['objects']:
 if r['layer']!='建-墙-砖':continue
 ps=np.array([uv(p)for p in r['points']]);ls.append(LineString(ps));ax.plot(*ps.T,c='k',lw=.8);m=ps.mean(axis=0);ax.text(*m,str(r['index']),fontsize=8,color='r')
net=unary_union(ls);polys=list(polygonize(unary_union(snap(net,net,.001))));regions=[]
for i,p in enumerate(polys):
 if p.area<.01:continue
 regions.append({'index':i,'outer':list(p.exterior.coords),'holes':[list(q.coords)for q in p.interiors],'area':p.area,'centroid':list(p.centroid.coords)[0],'bbox':p.bounds});m=p.representative_point();ax.text(m.x,m.y,'r'+str(i),fontsize=10,color='blue');ax.fill(*p.exterior.xy,alpha=.12)
ax.set_aspect('equal');fig.savefig(w/'3F-CAD-UV.png',dpi=150);(w/'grand-regions.json').write_text(json.dumps({'basis':B,'regions':regions},indent=2));print('regions',len(regions),[(r['index'],round(r['area']/1e6,3),[round(q)for q in r['centroid']])for r in regions])
