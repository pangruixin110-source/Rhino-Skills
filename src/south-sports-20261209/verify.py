import hashlib,json
from pathlib import Path
import rhino3dm as r
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
W=Path.cwd(); p=json.loads((W/'build.json').read_text())
base=W.parent/'south-cad-20261208/slab-review-v8.3dm'
f=W/'sports-readback.3dm'
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(f)==p['output_sha256'] and sha(base)==p['baseline_sha256']
a,b=map(lambda f:r.File3dm.Read(str(f)),[base,f])
assert b.ArchiveVersion==80
def ids(f):return {str(o.Attributes.Id):o for o in f.Objects}
old,new=ids(a),ids(b)
assert set(old)-set(new)==set(p['removed'])
assert set(new)-set(old)==set(p['added'])
def cv(g):return g.Encode()['data']
def props(a):return (a.Name,a.LayerIndex,a.MaterialIndex,a.LinetypeIndex,a.ColorSource,a.ObjectColor,a.Mode,a.GetUserStrings(),list(a.GetGroupList2()))
bad=[]
for sid in old.keys()&new.keys():
    x,y=old[sid],new[sid]
    if cv(x.Geometry)!=cv(y.Geometry):bad.append((sid,a.Layers[x.Attributes.LayerIndex].FullPath,type(x.Geometry).__name__))
    if sid not in p['recolored']:assert props(x.Attributes)==props(y.Attributes),sid
    else:
        assert b.Layers[y.Attributes.LayerIndex].FullPath.startswith('AI建模::运动场分区::')
        assert y.Attributes.ObjectColor==b.Layers[6].Color
print('geometry diffs',len(bad),bad[:15])
assert not bad
assert [(x.Id,x.FullPath,x.Color) for x in a.Layers]==[(x.Id,x.FullPath,x.Color) for x in b.Layers]
assert [(x.Id,x.Name,x.GetObjectIds()) for x in a.InstanceDefinitions]==[(x.Id,x.Name,x.GetObjectIds()) for x in b.InstanceDefinitions]
refs=json.loads((W/'line-reference.json').read_text())
parts={}
for sid in p['added']:
 o=new[sid]; g=o.Geometry; t=o.Attributes
 assert g.IsValid and g.IsSolid and b.Layers[t.LayerIndex].FullPath.startswith('AI建模::')
 rings=[[(q.X,q.Y) for q in g.Profile3d(i,0).TryGetPolyline()] for i in range(g.ProfileCount)]
 poly=Polygon(rings[0],rings[1:])
 import shapely.validation;assert poly.is_valid,(sid,t.Name,shapely.validation.explain_validity(poly),[Polygon(x).bounds for x in rings][:6])
 parts.setdefault(t.GetUserString('SportsFloor'),[]).append((poly,t))
from shapely.geometry.polygon import orient
for fl,rows in parts.items():
 ref=refs[fl]
 cov=unary_union([p for p,t in rows if t.GetUserString('AIRole') in ('sports_marking_20261209','sports_lane_20261209')]).buffer(1)
 src=[LineString(q['points']) for q in ref['source']]
 missing=sum(x.difference(cov).length for x in src)
 assert missing<1,(fl,missing)
 ref['readback_missing_mm']=missing
 fig,ax=plt.subplots(figsize=(8,8))
 for poly,attr in rows:
  pp=orient(poly)
  combined=MPath.make_compound_path(*[MPath(list(k.coords),closed=True) for k in [pp.exterior,*pp.interiors]])
  ax.add_patch(PathPatch(combined,facecolor=[c/255 for c in attr.ObjectColor],edgecolor='none'))
 ax.set_facecolor('#e4e6e8');ax.autoscale();ax.set_aspect('equal');ax.set_title(f'{fl} — layout from saved Rhino 8 geometry')
 ax.set_xticks([]);ax.set_yticks([]);fig.savefig(W/f'{fl}-运动场.png',dpi=150,bbox_inches='tight')
q=dict(unchanged_geometry=len(set(new)&set(old)),sports_attr_changed=len(p['recolored']),new=len(p['added']),removed=len(p['removed']),format=80,coverage={k:dict(missing_mm=v['readback_missing_mm'],outside_support_mm=v['outside_support_mm']) for k,v in refs.items()})
print(q)
(W/'qa.json').write_text(json.dumps(q,ensure_ascii=False,indent=2))
