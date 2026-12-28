import json
from pathlib import Path
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parent;O=R.parent/'south-stairs-20261118';P=json.load(open(R/'all-plan-final.json'));F=json.load(open(O/'flights-draft.json'));C=json.load(open(O/'stair-clusters-draft.json'));oldP=json.load(open(O/'5f-native-plan.json'));geos=[]
for a in P['assemblies']:geos.append((set([a['lo'],a['hi']]),Polygon(a['hole']['outer']),a['key']))
for c in oldP['cores']:
 if c['type']=='square_four_flights':b=(c['x0'],c['y0'],c['x5'],c['y5'])
 elif c['type']=='U_vertical_north':b=(c['x0'],c['y0'],c['x3'],c['outer'])
 elif c['type']=='U_vertical_south':b=(c['x0'],c['outer'],c['x3'],c['y1'])
 elif c['type']=='U_horizontal_west':b=(c['outer'],c['y0'],c['x1'],c['y3'])
 else:b=(c['x0']-303,c['y0'],c['outer'],c['y3'])
 geos.append((set(['3F','4F','5F','6F'])if c['key']=='N02'else(set(['4F','5F','6F'])if c['up6']else set(['4F','5F'])),box(*b),c['key']))
uncovered=[]
for v in F:
 if v['floor']=='GF'and v['cluster']==0:continue
 if (v['floor'],v['cluster'])in [('GF',11),('1F',13)]:continue # Explicit user: upper complete plan governs these offset ends
 pts=[p for l in v['lines']for p in l];pt=Point(sum(p[0]for p in pts)/len(pts),sum(p[1]for p in pts)/len(pts));match=[k for fl,p,k in geos if v['floor']in fl and p.buffer(100).covers(pt)]
 if not match:uncovered.append({'floor':v['floor'],'group':v['cluster'],'count':v['line_count'],'xy':list(pt.coords)[0]})
print('Uncovered regular tread groups:',uncovered);json.dump(uncovered,open(R/'coverage-uncovered.json','w'),indent=2)
