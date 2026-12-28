from pathlib import Path
from collections import defaultdict, Counter
import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import set_precision
import importlib.util
R=Path(__file__).resolve().parent
d=json.loads((R/'cad-paths.json').read_text())['leaves']
frame=next(o for o in d if o['layer']=='建-图框' and o['bbox'][0][1]<-2400000)
ox,oy,_=frame['bbox'][0]
# Histogram of the original coordinate phase within the frame.
phase=(-.20812734,.77292689)
def pt(p):
    return (p[0]-ox,p[1]-oy)
def vertices(o):
    return [pt(p) for p in o['points']]
def snap(p):
    return tuple(round(a-b)+b for a,b in zip(p,phase))
def zone(o):
    return frame['bbox'][0][1]<=o['bbox'][0][1]<frame['bbox'][1][1]
def parts(g):
    return [g] if g.geom_type=='Polygon' else [q for h in getattr(g,'geoms',[]) for q in parts(h)]
def pol(g):
    return [{'outer':list(h.exterior.coords),'holes':[list(i.coords) for i in h.interiors]} for h in parts(g) if h.area>.01]
def boxq(x0,y0,x1,y1):
    a=snap((x0,y0));b=snap((x1,y1));return box(*a,*b)
def profile(poly):
    return Polygon([snap(p) for p in poly])
def bounds(a):
    return [min(o['bbox'][0][0]-ox for o in a),min(o['bbox'][0][1]-oy for o in a),
            max(o['bbox'][1][0]-ox for o in a),max(o['bbox'][1][1]-oy for o in a)]
def lineparts(g):
    if g.geom_type=='LineString' and not g.is_empty:return [g]
    return [h for q in getattr(g,'geoms',[]) for h in lineparts(q)]
src=[o for o in d if zone(o) and o['layer']=='建-墙-砖' and len(o.get('points',[]))>1 and o['length']>1]
lines=[LineString([snap(p) for p in vertices(o)]) for o in src]
wall=unary_union([h for h in polygonize(unary_union(lines)) if h.buffer(-250).is_empty])
# Select actual terminal instances. Linework for room entries occurs twice in CAD as a swing block and reference baseline.
groups=defaultdict(list)
for o in d:
    if zone(o) and o['path']:
        groups[(o['layer'],tuple(o['path']))].append(o)
doors=[];windows=[];furniture=[]
def find_open(a,b,expected,role):
    dx=b[0]-a[0];dy=b[1]-a[1]
    length=math.hypot(dx,dy)
    if max(abs(dx),abs(dy))<abs(dx)+abs(dy)-4:
        return None
    along=0 if abs(dx)>abs(dy) else 1
    n=1-along
    mid=(a[n]+b[n])/2
    c=(a[along]+b[along])/2
    l=a[along] if a[along]<b[along] else b[along]
    h=max(a[along],b[along])
    def section(t):
        points=[(c-1800,t),(c+1800,t)] if along==0 else [(t,c-1800),(t,c+1800)]
        return sorted((min(v[along] for v in k.coords),max(v[along] for v in k.coords)) for k in lineparts(wall.intersection(LineString(points))) if k.length>.01)
    candidates=[]
    for offset in range(-180,181,10):
        t=mid+offset; intervals=section(t)
        for (_,x),(y,_) in zip(intervals,intervals[1:]):
            w=y-x
            if not 250<w<2100 or abs((x+y)/2-c)>200 or abs(w-expected)>max(240,expected*.27):continue
            score=abs(x-l)*.25+abs(y-h)*.25+abs(w-expected)*.25+abs(offset)*.25
            candidates.append((score,t,x,y))
    if not candidates:
        return None
    _,t,l,h=min(candidates)
    # Recover the strip depth by intersecting both physical jambs just outside the opening.
    def jamb(a):
        p=[(a,t-450),(a,t+450)] if along==0 else [(t-450,a),(t+450,a)]
        return [(min(u[n] for u in k.coords),max(u[n] for u in k.coords)) for k in lineparts(wall.intersection(LineString(p))) if k.length>=70 and min(u[n] for u in k.coords)-.01<=t<=max(u[n] for u in k.coords)+.01]
    one,two=jamb(l-3),jamb(h+3)
    if not one or not two:return None
    low=max(one[0][0],two[0][0]);high=min(one[0][1],two[0][1])
    if high-low<60:return None
    # When the two jambs align in a long return wall, use the finite transverse wall at the opening.
    if high-low>350:return None
    ob=box(l,low,h,high) if along==0 else box(low,l,high,h)
    ca=[l,(low+high)/2] if along==0 else [(low+high)/2,l]
    cb=[h,(low+high)/2] if along==0 else [(low+high)/2,h]
    return ob,ca,cb
def item(kind,b,path):
    furniture.append(dict(kind=kind,bbox=b,source=path))
unknown=[]
for (layer,path),leaves in groups.items():
    name=leaves[0]['names'][-1]
    x0,y0,x1,y1=bounds(leaves)
    if layer=='FF-FURN':
        for o in leaves:
            bb=bounds([o]);w=bb[2]-bb[0];h=bb[3]-bb[1]
            if o.get('closed') and abs(w-500)<2 and abs(h-2000)<2:item('书桌',bb,path)
            if o.get('closed') and abs(w-433)<3 and abs(h-566)<3:item('水池',bb,path)
    elif layer.startswith('A_FLOR_FTMT_MOVE'):
        if name=='A$C597b4c7d':item('椅子',[x0,y0,x1,y1],path)
        elif name=='zw$6B27':item('床',[x0,y0,x1,y1],path)
        elif 1800<x1-x0<1950 and 400<y1-y0<500:item('阳台柜',[x0,y0,x1,y1],path)
    elif layer.startswith('A_EQPM_TACC'):
        kind={'U23':'淋浴','XYJ':'洗衣机','$plan$00002826':'坐便器'}.get(name)
        if kind:item(kind,[x0,y0,x1,y1],path)
    elif layer.startswith('A_EQPM_SMAL') and name.startswith('空调'):item('空调机位',[x0,y0,x1,y1],path)
    elif layer=='建-窗':
        a,b=(x0,(y0+y1)/2),(x1,(y0+y1)/2)
        windows.append(dict(a=a,b=b,poly=pol(boxq(x0,y0,x1,y1)),source=list(path)))
    elif layer=='建-门':
        arcs=[o['arc'] for row in leaves for o in [row,*row.get('segments',[])] if 'arc' in o]
        kind='平开门'
        if name=='U34':a,b=(x0,(y0+y1)/2),(x1,(y0+y1)/2);kind='推拉门'
        elif name=='$DorLib2D$00000033':a,b=(x0,y0),(x0,y1);kind='卫生间折叠门'
        elif name=='G$C72E0F70B':a,b=(x0,y0),(x0,y1);kind='电梯门'
        elif name=='U22':a,b=(x0,y0),(x0,y1)
        elif arcs:
            q=arcs[0];center=pt(q['center'])
            options=[pt(e) for e in q['ends']]
            if name=='U31':
                b=min(options,key=lambda p: LineString([center,p]).intersection(wall).length)
            else:b=max(options,key=lambda z:abs(z[0]-center[0]))
            a=center
        elif name=='DFSAETRGFG_C_R0R0':
            a,b=(x0,y0),(x1,y1)
        else:continue
        found=find_open(a,b,math.dist(a,b),kind)
        if not found:
            unknown.append(dict(name=name,kind=kind,a=a,b=b,source=path))
            continue
        opening,pa,pb=found
        doors.append(dict(a=pa,b=pb,poly=pol(opening),kind=kind,source=list(path)))
# These six archived CAD symbols are offset from the paired jambs. Use the actual jamb coordinates.
unresolved=[]
for row in unknown:
    a,b=row['a'],row['b']
    if row['name']=='$DorLib2D$00000033':
        xx=min((89348,95948),key=lambda p:abs(p-a[0]))
        yy=round(min(a[1],b[1]))
        dims=(xx,yy,xx+100,yy+900)
        ca=(xx+50,yy);cb=(xx+50,yy+900)
    elif row['name']=='U31' and a[0]>83000:
        dims=(83348,91717,84248,91917);ca=(83348,91817);cb=(84248,91817)
    elif row['name']=='U31':
        dims=(81148,92067,81348,92967);ca=(81248,92067);cb=(81248,92967)
    else:
        unresolved.append(row);continue
    br=boxq(*dims)
    assert br.intersection(wall).area < .01, (row,br.intersection(wall).area)
    near=br.boundary.intersection(wall.boundary).length
    assert near>=190, (row,near)
    doors.append(dict(a=snap(ca),b=snap(cb),poly=pol(br),kind=row['kind'],source=list(row['source'])))
unknown=unresolved
# Railing perimeter links align with adjacent external wall returns; preserve separate 3F and RF treatments in native script.
foot=profile([(80548,103467),(100948,103467),(100948,95417),(99348,95417),(99348,93517),(97848,93517),(97848,86167),(81148,86167),(81148,93467),(80548,93467)])
west=profile([(80748,99717),(82148,99717),(82148,98317),(84448,98317),(84448,102617),(80748,102617)])
east=boxq(97848,98617,100748,102617)
elevator=boxq(80748,93667,82948,95867)
rails=[]
for i in [443,651,859,1067,1297,1430,1510,1718,2054,2138,2139,2141,2146,2157]:
    o=json.loads((R/'cad-survey.json').read_text())['leaves'][i]
    assert o['layer']=='建-三维-栏杆'
    rails.append([snap(p) for p in vertices(o)])
def op(x):return Polygon(x['poly'][0]['outer'])
full=unary_union([wall,*map(op,doors+windows)])
open_doors=unary_union(list(map(op,doors)))
open_windows=unary_union(list(map(op,windows)))
assert open_doors.intersection(open_windows).area<.01
spec=importlib.util.spec_from_file_location('stages',Path.home()/'.codex/skills/rhino-planar-solids/scripts/plan_stages.py')
st=importlib.util.module_from_spec(spec);spec.loader.exec_module(st)
bands=[(0,1200,full.difference(open_doors)),
       (1200,2200,full.difference(unary_union([open_doors,open_windows]))),
       (2200,2400,full.difference(open_windows)),
       (2400,3300,full)]
components=[]
for p in parts(full):
    if p.area<1:continue
    origin=list(p.bounds[:2])
    stage=st.plan_stages([dict(z0=lo,z1=hi,polygons=pol(g.intersection(p))) for lo,hi,g in bands])
    for layer in stage['levels']+stage['caps']:
        for q in layer['polygons']:
            q['outer']=[[x-origin[0],y-origin[1]] for x,y in q['outer']]
            q['holes']=[[[x-origin[0],y-origin[1]] for x,y in h] for h in q['holes']]
    components.append(dict(origin=origin,stage=stage))

r=dict(components=components,wall=pol(wall),full_wall=pol(full),doors=doors,doors_unresolved=unknown,windows=windows,
       furniture=furniture,slab=pol(foot),stairs_holes=pol(unary_union([west,east])),elevator=pol(elevator),rails=rails,
       stats=dict(wall=wall.area/1e6,doors=len(doors),windows=len(windows),furniture=Counter(x['kind'] for x in furniture)))
(R/'dorm-plan.json').write_text(json.dumps(r,ensure_ascii=False))
print(r['stats'])
for row in unknown: print(row['name'],row['kind'],[[round(v) for v in row[k]] for k in ('a','b')])
print('window',[(x['a'],x['b']) for x in windows])
