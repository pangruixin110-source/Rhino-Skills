from pathlib import Path
import sys,json,statistics
sys.path.insert(0,str(Path.cwd()))
from plot import groups
import rhino3dm as r
W=Path.cwd()
f=r.File3dm.Read(json.loads((W/'publication.json').read_text())['path'])
target=next(o for o in f.Objects if str(o.Attributes.Id)=='5582008e-7005-43c0-8615-4c4ff78f077f')
b=target.Geometry
# Each source face is a vertical quad. Identify its station range using individual vertices.
pairs=[]
for index,face in enumerate(b.Faces):
    g=face.DuplicateFace(False)
    xy=sorted({(round(v.Location.X,2),round(v.Location.Y,2)) for v in g.Vertices})
    assert len(xy)==2 and len(g.Vertices)==4,(index,xy,len(g.Vertices))
    zz=[v.Location.Z for v in g.Vertices]
    pairs.append(dict(index=index,xy=xy,low=min(zz),high=max(zz)))
print(pairs)
marks=[]
for l,xy in groups['B']:
    xs,ys=zip(*xy)
    if l==2 and len(xy)==5 and 170<max(xs)-min(xs)<245 and abs(max(ys)-min(ys)-6300)<1 and abs(min(ys)+2101003.1)<1:
        marks.append((min(xs)+max(xs))/2)
marks=sorted({round(x,3) for x in marks})
assert len(marks)==15,marks
origin=1995357.7086981134
south=[p for p in pairs if min(y for x,y in p['xy'])<28000 and max(y for x,y in p['xy'])<34000]
north=[p for p in pairs if all(y>103100 for x,y in p['xy'])]
assert len(south)==3 and len(north)==4,(south,north)
lines=[]
def put(p,x,side,source):
    (xa,ya),(xb,yb)=p['xy']
    assert xa<x<xb
    y=ya+(yb-ya)*(x-xa)/(xb-xa)
    lines.append(dict(face=p['index'],side=side,source=source,a=[x,y,p['low']],b=[x,y,p['high']]))
for m in marks:
    x=m-origin
    found=[p for p in south if p['xy'][0][0]+20<x<p['xy'][1][0]-20]
    # Terminal thin pairs at the source ends are profile boundaries.
    if not found or x>max(p['xy'][1][0] for p in south)-120 or x<min(p['xy'][0][0] for p in south)+120:continue
    put(found[0],x,'南侧','南立面竖向分隔')
# The supplied north elevation shows the low fence. Adopt the south elevation's
# repeated bay spacing on the existing straight north-facing mesh face.
north_main=max(north,key=lambda p:p['xy'][1][0]-p['xy'][0][0])
xa,xb=[pt[0] for pt in north_main['xy']]
pitch=statistics.median([b-a for a,b in zip(marks,marks[1:]) if 3800<b-a<4200])
n=round((xb-xa)/pitch)
for i in range(1,n):
    put(north_main,xa+(xb-xa)*i/n,'北侧','按南立面常用模数等分既有北侧网面')
(W/'rev2/lines.json').write_text(json.dumps(dict(mesh=str(target.Attributes.Id),lines=lines,nominal_pitch=pitch),ensure_ascii=False,indent=2))
print([(q['side'],q['face'],[round(n,1) for n in q['a']]) for q in lines])
