import Rhino,json,re
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/'
fr=json.load(open(r+'frames-texts.json'))['frames'];rows=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
for j in [0,1,2,3]:
 a,b=fr[j]['bbox'];counts=Counter();closed=[]
 for o in doc.Objects:
  g=o.Geometry;bb=g.GetBoundingBox(True);p=bb.Center
  if not (a[0]<=p.X<=b[0] and a[1]<=p.Y<=b[1]):continue
  name=dec(doc.Layers[o.Attributes.LayerIndex].Name);counts[name]+=1
  if isinstance(g,G.Curve) and g.IsClosed:
   amp=G.AreaMassProperties.Compute(g)
   if amp and amp.Area>1e6:closed.append({'id':str(o.Id),'layer':name,'area':amp.Area,'bbox':[[bb.Min.X-a[0],bb.Min.Y-a[1]],[bb.Max.X-a[0],bb.Max.Y-a[1]]]})
 rows.append({'frame':j,'counts':dict(counts),'closed':closed})
result=rows
