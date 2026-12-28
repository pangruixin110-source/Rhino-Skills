import Rhino,json,re
G=Rhino.Geometry;root='.//artifacts/south-multifloor-20261105/';f=json.load(open(root+'frames-texts.json',encoding='utf-8'))['frames'][11];origin=f['bbox'][0];items=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
for o in doc.Objects:
 name=dec(doc.Layers[o.Attributes.LayerIndex].Name);g=o.Geometry
 if name not in ['0-机动车道','场地-道路'] or not isinstance(g,G.Curve):continue
 b=g.GetBoundingBox(True)
 if b.Max.X<f['bbox'][0][0] or b.Min.X>f['bbox'][1][0] or b.Max.Y<f['bbox'][0][1] or b.Min.Y>f['bbox'][1][1]:continue
 ok,ps=g.TryGetPolyline()
 if not ok:
  c=g.ToPolyline(.2,.01,0,0)
  if c is None:continue
  ok,ps=c.TryGetPolyline()
 items.append({'layer':name,'closed':g.IsClosed,'points':[[p.X-origin[0],p.Y-origin[1]] for p in ps]})
json.dump(items,open(root+'site-source.json','w',encoding='utf-8'),ensure_ascii=False);result={'curves':len(items)}
