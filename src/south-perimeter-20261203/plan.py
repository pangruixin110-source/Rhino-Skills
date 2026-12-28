from pathlib import Path
from plot import *
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
from shapely import set_precision
from collections import Counter
import numpy as np,json
from math import hypot

rows=groups['B']
frame=next(xy for l,xy in rows if l==6 and len(xy)==5)
ox,oy=np.min(frame,axis=0)
assert np.allclose(np.ptp(frame,axis=0),[168200,118800],atol=.01)
def local(x,y): return x-ox,y-oy
def poly(xy): return set_precision(Polygon([local(*p) for p in xy]),.001)
def parts(g):
    if g.geom_type=='Polygon':
        if g.area>=2: yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms: yield from parts(p)
result=[]
def emit(g,side,kind,lo,hi):
    lo=lo if callable(lo) else lambda x,y,k=lo:k
    hi=hi if callable(hi) else lambda x,y,k=hi:k
    for p in parts(g):
        assert not p.interiors and p.is_valid
        ring=list(p.exterior.coords)[:-1]
        low=[lo(x,y) for x,y in ring]; high=[hi(x,y) for x,y in ring]
        if max(h-l for l,h in zip(low,high))<1:continue
        assert min(h-l for l,h in zip(low,high))>=0.9,(side,kind,low,high)
        result.append(dict(side=side,kind=kind,xy=ring,low=low,high=high,area=p.area))
def section(g,axis,a,b):
    return g.intersection(box(a,-1e7,b,1e7) if axis==0 else box(-1e7,a,1e7,b))
def graded(g,side,kind,axis,knots,low_over,high_over):
    pts=[(a-(ox if axis==0 else oy),z) for a,z in knots]
    bb=g.bounds
    ends=[(min(bb[axis]-1,pts[0][0]-1),pts[0][1]),*pts,(max(bb[axis+2]+1,pts[-1][0]+1),pts[-1][1])]
    ends=sorted({i:j for i,j in ends}.items())
    for (a,z0),(b,z1) in zip(ends,ends[1:]):
        if b<=bb[axis] or a>=bb[axis+2]:continue
        f=lambda x,y: z0+((x,y)[axis]-a)*(z1-z0)/(b-a)
        lo=lambda x,y:low_over(f(x,y))
        hi=lambda x,y:high_over(f(x,y))
        emit(section(g,axis,a,b),side,kind,lo,hi)
north=[(2007755.5,-50),(2084205.5,-50),(2104305.5,-2350),(2113305.5,-2350),(2127605.5,-3100)]
west=[(-2049578.2,-500),(-2044389.1,-200),(-2032778.2,-50),(-1978739.1,-50)]
south=[(2004298.8,-500),(2054539.8,-500),(2062583.5,-650),(2101262.4,-2300),(2122005.5,-3000)]
top=[]
module_records=[]
gate=[]
for o in f.Objects:
    if o.Attributes.IsInstanceDefinitionObject or o.Attributes.LayerIndex!=15:continue
    g=o.Geometry
    if isinstance(g,r.InstanceReference):
        name=defs[g.ParentIdefId].Name
        ps=[poly(xy) for _,xy in lines(o) if len(xy)>3 and xy[0]==xy[-1]]
        if name=='cxzc':
            ps.sort(key=lambda p:p.area,reverse=True)
            module_records.append(ps)
        elif name in ('U55','U57'):
            gate.extend(ps)
    else:
        pts=[(p.X,p.Y) for p in g.TryGetPolyline()]
        if len(pts)>3 and pts[0]==pts[-1]:
            top.append((len(pts),poly(pts)))
assert len(module_records)==22 and len(gate)==48
for i,ps in enumerate(module_records):
    footprint,panel,post,*bars=ps
    assert len(bars)==60 and abs(post.area-360000)<100
    x,y=footprint.centroid.coords[0]
    n=footprint.bounds[2]-footprint.bounds[0]>1000
    side='北侧' if n else '西侧'
    axis=0 if n else 1
    profile=north if n else west
    # In the north elevation the eleven metal bays stop at the broad terminal pier.
    solid=n and footprint.bounds[0]+ox>2100500
    graded(footprint,side,'实墙或基座',axis,profile,lambda z:z-150,lambda z:250)
    if solid:
        if footprint.bounds[0]+ox<2100600:
            emit(post,side,'柱墩',250,2650)
        continue
    emit(post,side,'柱墩',250,2650)
    emit(panel,side,'横框',2320,2350)
    for bar in bars:
        emit(bar,side,'金属竖杆',250,2320)

for count,p in top:
    x,y=p.centroid.x+ox,p.centroid.y+oy
    a=p.area
    if count==25:
        main=p;continue
    if count==7:
        graded(p,'西北转角','实墙或基座',1,west,lambda z:z-150,lambda z:250)
        emit(p,'西北转角','柱墩',250,2350)
    elif x>2126000 and y>-1981500:
        if a>7000000:
            emit(p,'东北端头','实墙或基座',-3250,-100)
        else:
            graded(p,'北侧','实墙或基座',0,north,lambda z:z-150,lambda z:600 if x>2130000 else 250)
    elif 2011600<x<2012500 and a>5000000:
        emit(p,'西侧内返','实墙或基座',lambda x,y:-650-(y-38630)*0.0929,1900)
    elif 2053200<x<2053800 and 380000<a<395000:
        emit(p,'南侧入口','柱墩',-650,2500)
    elif 2039000<x<2041000 and 80000<a<100000:
        emit(p,'南侧入口','柱墩',-650,1900)
    # The large west rectangle coincides with existing ground/building context.
    # Typical bay envelopes and individual fence strip outlines duplicate the instances.

# Main oblique run follows the exact double-line ring and retains every turn.
# Elevation segments are separated at their return so the E/S profiles do not cross the corner.
sx,sy=local(2121600,-2053550)
south_wall=section(main,1,-1e7,sy)
east_wall=main.difference(south_wall)
graded(south_wall,'南侧斜段','实墙或基座',0,south,lambda z:z-150,lambda z:z+2400)
east_grade=[(-2053550,-3000),(-2041860,-3184),(-2025984,-3184),(-1996839,-3000)]
graded(east_wall,'东侧斜段','实墙或基座',1,east_grade,lambda z:z-150,lambda z:z+300)
# Project the metal bars in the east elevation onto the corresponding oblique double-line plan.
east_bars=[]
for l,xy in rows:
    if l!=2 or len(xy)!=5:continue
    ar=np.array(xy);dx,dy=np.ptp(ar,axis=0)
    if 2069<dx<2071 and 19<dy<21 and np.min(ar[:,0])>2215500:
        east_bars.append(tuple(np.mean([ar.min(0),ar.max(0)],axis=0)))
assert len(east_bars)==156
east_bars.sort(key=lambda p:p[1])
def east_z(y): return float(np.interp(y+oy,[a for a,_ in east_grade],[z for _,z in east_grade]))+300
def axis_at(y):
    q=east_wall.intersection(LineString([(100000,y),(160000,y)]))
    if q.geom_type=='MultiLineString': q=max(q.geoms,key=lambda g:g.centroid.x)
    assert q.length>200,(y,q.wkt)
    return q.centroid.x
def bar_footprint(x,y,w,d,ux,uy):
    return Polygon([(x+ux*a-uy*b,y+uy*a+ux*b) for a,b in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]])
for _,yy in east_bars:
    xx,y=local(0,yy)
    x=axis_at(y)
    ux=axis_at(y+10)-axis_at(y-10);uy=20
    h=hypot(ux,uy)
    emit(bar_footprint(x,y,20,100,ux/h,uy/h),'东侧斜段','金属竖杆',east_z(y),east_z(y)+2070)
bays=[[]]
for _,yy in east_bars:
    if bays[-1] and yy-bays[-1][-1]>400:bays.append([])
    bays[-1].append(yy)
for idx,bay in enumerate(bays):
    a,b=bay[0]-60-oy,bay[-1]+60-oy
    ax,bx=axis_at(a),axis_at(b)
    rail=LineString([(ax,a),(bx,b)]).buffer(50,cap_style='flat')
    emit(rail,'东侧斜段','横框',lambda x,y:east_z(y)+2070,lambda x,y:east_z(y)+2100)
    if idx:
        pa=a-1000
        post=section(east_wall,1,pa,a)
        emit(post,'东侧斜段','柱墩',lambda x,y:east_z(y),lambda x,y:east_z(y)+2400)
for p in gate:
    emit(p,'南侧入口','金属竖杆',-200,1610)
u=sorted([(p.centroid.x,p.centroid.y) for p in gate])
for start,end in [(0,3),(4,17),(18,31),(32,47)]:
    a,b=u[start],u[end]
    rail=LineString([a,b]).buffer(38,cap_style='square')
    emit(rail,'南侧入口','横框',-250,-200)
    emit(rail,'南侧入口','横框',1610,1660)
Path('plan.json').write_text(json.dumps(dict(origin=[ox,oy],source='20261203 围墙.3dm',solids=result),ensure_ascii=False))
print('origin',ox,oy,'components',Counter((r['side'],r['kind']) for r in result))
