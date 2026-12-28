import json,collections,math
from pathlib import Path
import rhino3dm as r
F=r.File3dm.Read('cad-native.3dm')
frames=json.loads(Path('frames.json').read_text())
defs={d.Id:d for d in F.InstanceDefinitions}
objs={o.Attributes.Id:o for o in F.Objects}
focus={
 'slab':None,'wall':{'建-墙-砖','建-门','建-窗','A_DOOR(门)','建-三维-窗框','建-三维-玻璃'},
 'stairs':{'建-楼梯','STAIR'},'landscape':{'0-景观台阶','建-三维-栏杆'},
 'sports':{'Z-SITE-SPRT(体育活动场地)','面积','景观-地砖','16-FURNITURE','0'},
 'dorm':{'建-墙-砖','建-门','建-窗','建-三维-栏杆','FF-FURN','A_EQPM_TACC(洁具)'}}
out=collections.defaultdict(list)
def walk(o,xf,path=(),inherit=''):
 g=o.Geometry
 layer=F.Layers[o.Attributes.LayerIndex].FullPath
 if layer=='0' and inherit:layer=inherit
 if isinstance(g,r.InstanceReference):
  if len(path)>=12:return
  for k in defs[g.ParentIdefId].GetObjectIds():walk(objs[k],r.Transform.Multiply(xf,g.Xform),path+(str(o.Attributes.Id),),layer)
 elif isinstance(g,r.Curve):
  g=g.Duplicate();g.Transform(xf);bb=g.GetBoundingBox();p=bb.Center
  fr=next((q for q in frames if all(q['origin'][i]-.02<=(p.X,p.Y)[i]<=q['max'][i]+.02 for i in range(2))),None)
  if not fr or '图框' in layer:return
  role=fr['role']
  if focus[role] is not None and layer not in focus[role]:return
  ox,oy=fr['origin']
  q=g.TryGetPolyline()
  if not q:
   d=g.Domain
   q=[g.PointAt(d.T0+(d.T1-d.T0)*i/64) for i in range(65)]
  rec=dict(id=str(o.Attributes.Id),path=path,layer=layer,type=type(g).__name__,closed=g.IsClosed,xy=[[p.X-ox,p.Y-oy] for p in q])
  arc=g.TryGetArc()
  if arc is not None:
   rec['arc']=dict(center=[arc.Center.X-ox,arc.Center.Y-oy],radius=arc.Radius,ends=[rec['xy'][0],rec['xy'][-1]])
  out[role+'-'+fr['floor']].append(rec)
for o in F.Objects:
 if not o.Attributes.IsInstanceDefinitionObject:walk(o,r.Transform.Identity())
Path('vectors.json').write_text(json.dumps(out,ensure_ascii=False))
for k in sorted(out):
 c=collections.Counter((r['layer'],r['closed']) for r in out[k]);print(k,dict(c))
