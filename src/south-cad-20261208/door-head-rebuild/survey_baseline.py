import Rhino,json,collections
from pathlib import Path
W=Path('.//artifacts/south-cad-20261208')
F=Rhino.FileIO.File3dm.Read(str(W.parent/'south-sports-20261209/sports-readback.3dm'))
counts=collections.Counter(); sl=[]
for o in F.Objects:
 a=o.Attributes;g=o.Geometry; l=F.Layers[a.LayerIndex].FullPath;role=a.GetUserString('AIRole')
 if l in ['AI建模::建-墙-砖','AI建模::建-门','AI建模::建-窗']:counts['|'.join(str(x or '') for x in [l,role,a.GetUserString('BuildingZone'),a.GetUserString('AIFloor')])]+=1
 if (role or '').startswith('sports_') or (l=='AI建模::0-楼板线' and a.Name and 'field' in a.Name):
  bb=g.GetBoundingBox(True); r=dict(id=str(a.ObjectId),name=a.Name,role=role,layer=l,z=[bb.Min.Z,bb.Max.Z],type=str(g.GetType().Name))
  if isinstance(g,Rhino.Geometry.Extrusion):
   r['profiles']=[]
   for i in range(g.ProfileCount):
    c=g.Profile3d(i,0);ok,pl=c.TryGetPolyline()
    if not ok:pl=[c.PointAtNormalizedLength(j/1000) for j in range(1001)]
    r['profiles'].append([[p.X,p.Y] for p in pl])
  sl.append(r)
(W/'door-head-rebuild/baseline.json').write_text(json.dumps(dict(counts=counts,slabs=sl),ensure_ascii=False))
result={'counts':counts,'slab_groups':collections.Counter(x['role'] for x in sl)}
