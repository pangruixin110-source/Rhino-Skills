from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
w=Path.cwd()
cad=json.loads((w/'new-plan.json').read_text())
old=json.loads((w/'old-window-axes.json').read_text())
new=json.loads((w/'readback-axes.json').read_text())
prev=json.loads((w.parent/'south-cad-20261208/wall-candidate/new-plan.json').read_text())
def lines(g):return [g] if g.geom_type=='LineString' and not g.is_empty else [v for x in getattr(g,'geoms',[]) for v in lines(x)]
def polys(g):return [g] if g.geom_type=='Polygon' and not g.is_empty else [v for x in getattr(g,'geoms',[]) for v in polys(x)]
fig, axs=plt.subplots(2,2,figsize=(16,11),layout='constrained')
for i,k in enumerate(['1F','2F']):
 p=cad[k]
 src=unary_union([LineString(x['axis']) for x in p['window_sources']])
 oldl=unary_union([LineString([x['a'],x['b']]) for x in old[k]])
 nd=unary_union([LineString(x['points']) for x in new[k] if x['role']=='window_plane'])
 currentwalls=unary_union([Polygon(x['outer'],x['holes']) for x in p['wall_material']])
 oldwalls=unary_union([Polygon(x['outer'],x['holes']) for x in prev[k]['wall_material']])
 for j,a in enumerate(axs[i]):
  a.set_aspect('equal');a.grid(color='#dce2e8',lw=.35);a.set_axisbelow(True);a.tick_params(labelsize=7)
  context=oldwalls if j==0 else currentwalls
  for poly in polys(context):
   a.plot(*poly.exterior.xy,color='#626c79',lw=.55)
   for hole in poly.interiors:a.plot(*hole.xy,color='#626c79',lw=.45)
  if j==0:
   for x in lines(src.difference(oldl.buffer(1))):a.plot(*x.xy,color='#d67b11',lw=2.2)
   for x in lines(oldl.difference(src.buffer(1))):a.plot(*x.xy,color='#b33143',lw=2.4)
  else:
   for x in lines(nd):a.plot(*x.xy,color='#167b8b',lw=1.35)
   for poly in polys(currentwalls.difference(oldwalls)):
    a.fill(*poly.exterior.xy,color='#40639e',alpha=.75)
  a.set_title(f'{k}  '+('Previous model / missing and displaced windows' if j==0 else 'Rebuilt CAD window axes and restored walls'))
fig.savefig(w/'1F-2F-前后对照.png',dpi=135,facecolor='white')
