import Rhino,json,collections
from pathlib import Path
G=Rhino.Geometry;W=Path('.//artifacts/south-2f-raised-playground-20261126');F=Rhino.FileIO.File3dm.Read(str(W/'20261125-建模立面（加窗加楼梯）.3dm'));assert F;rows=[];horiz=[]
for o in F.Objects:
 a=o.Attributes;g=o.Geometry
 if a.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:continue
 b=g.GetBoundingBox(True);r={'id':str(o.Id),'type':g.GetType().Name,'layer':F.Layers[a.LayerIndex].FullPath,'name':a.Name,'users':{k:a.GetUserString(k)for k in a.GetUserStrings().AllKeys},'bbox':[list(b.Min),list(b.Max)],'crc':g.DataCRC(0)}
 if isinstance(g,G.TextEntity):r['text']=g.PlainText
 rows.append(r)
 if isinstance(g,G.Brep)and('板'in r['layer']or r['users'].get('AIRole','').startswith('slab'))and b.Min.Z<5500 and b.Max.Z>4300:
  for face in g.Faces:
   ok,pl=face.TryGetPlane(.01)
   if ok and abs(pl.Normal.Z)>.999:
    rings=[]
    for loop in face.Loops:
     cv=loop.To3dCurve();ok,ps=cv.TryGetPolyline()
     if not ok:cv=cv.ToPolyline(.05,.005,0,0);ok,ps=cv.TryGetPolyline()
     assert ok;rings.append({'type':str(loop.LoopType),'points':[[p.X,p.Y]for p in ps]})
    horiz.append({'id':r['id'],'z':pl.OriginZ,'loops':rings,'area':G.AreaMassProperties.Compute(face).Area})
(W/'baseline-objects.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(W/'baseline-2F-faces.json').write_text(json.dumps(horiz,indent=2));print('objects',len(rows),'layers',[(l.Index,l.FullPath)for l in F.Layers]);print('targetcandidates',[r for r in rows if ('板'in r['layer']and r['bbox'][0][2]<5500 and r['bbox'][1][2]>4300)or'landscape'in str(r['users'])]);print('framecurves',[r for r in rows if '图框'in r['layer']])
