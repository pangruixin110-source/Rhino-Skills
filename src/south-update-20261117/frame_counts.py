import Rhino,json,collections
r='.//artifacts/south-update-20261117/';frames=json.load(open(r+'frames-texts.json'))['frames'];rows=[]
for j,f in enumerate(frames):
 a,b=f['bbox'];cs=collections.Counter()
 for o in doc.Objects:
  p=o.Geometry.GetBoundingBox(True).Center
  if a[0]<=p.X<=b[0] and a[1]<=p.Y<=b[1]:cs[doc.Layers[o.Attributes.LayerIndex].Name]+=1
 rows.append({'j':j,'counts':dict(cs)})
json.dump(rows,open(r+'frame-counts.json','w'),ensure_ascii=False,indent=2);result=rows
