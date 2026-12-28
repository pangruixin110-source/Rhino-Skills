import Rhino,json,re
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';fr=json.load(open(r+'frames-texts.json'))['frames'];rows=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
for o in doc.Objects:
 name=dec(doc.Layers[o.Attributes.LayerIndex].Name);g=o.Geometry
 if name not in ['0-机动车道','场地-道路'] or not isinstance(g,G.Curve):continue
 bb=g.GetBoundingBox(True);p=bb.Center;frames=[j for j,f in enumerate(fr) if f['bbox'][0][0]<=p.X<=f['bbox'][1][0] and f['bbox'][0][1]<=p.Y<=f['bbox'][1][1]]
 rows.append({'id':str(o.Id),'layer':name,'frames':frames,'closed':g.IsClosed,'length':g.GetLength()})
result=rows
