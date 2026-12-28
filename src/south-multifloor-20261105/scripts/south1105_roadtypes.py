import Rhino,json,re
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';rows=[]
def dec(s):return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',lambda m:bytes.fromhex(m.group(1)).decode('gbk'),s or '')
for o in doc.Objects:
 name=dec(doc.Layers[o.Attributes.LayerIndex].Name)
 if name not in ['0-机动车道','场地-道路']:continue
 g=o.Geometry;b=g.GetBoundingBox(True);rows.append({'id':str(o.Id),'layer':name,'type':g.GetType().Name,'bbox':[[b.Min.X,b.Min.Y],[b.Max.X,b.Max.Y]],'inner':len(g.Get3dCurves(False) or []) if isinstance(g,G.Hatch) else None,'outer':len(g.Get3dCurves(True) or []) if isinstance(g,G.Hatch) else None})
result=rows
