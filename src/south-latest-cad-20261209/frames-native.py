from pathlib import Path
import Rhino,json,collections
G=Rhino.Geometry
w=Path('.//artifacts/south-latest-cad-20261209')
d=Rhino.FileIO.File3dm.Read(str(w/'cad-native.3dm'))
ls=collections.Counter()
labels=[];frames=[]
for o in d.Objects:
 a=o.Attributes;l=d.Layers[a.LayerIndex].FullPath;g=o.Geometry
 if a.IsInstanceDefinitionObject:continue
 ls[l]+=1
 if isinstance(g,G.TextEntity):
  q=g.Plane.Origin;labels.append((q.X,q.Y,g.PlainText,l))
 if l in ('建-图框','建-框') and isinstance(g,G.Curve):
  bb=g.GetBoundingBox(True)
  frames.append(dict(id=str(a.ObjectId),origin=[bb.Min.X,bb.Min.Y],max=[bb.Max.X,bb.Max.Y]))
for b in frames:
 x,y=b['origin'];u,v=b['max']
 b['titles']=list(dict.fromkeys(t for a,c,t,l in labels if x<=a<u and y<=c<v and (c-y<16000 or l=='建-图框')))
(w/'frame-inventory.json').write_text(json.dumps(frames,ensure_ascii=False,indent=2))
(w/'text-inventory.json').write_text(json.dumps(labels,ensure_ascii=False))
print(json.dumps({'root_layers':ls,'objects':d.Objects.Count,'frames':len(frames)},ensure_ascii=False))
