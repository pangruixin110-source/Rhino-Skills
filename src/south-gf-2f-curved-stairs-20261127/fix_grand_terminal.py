import sys
sys.path.append('/opt/homebrew/lib/python3.13/site-packages')
import Rhino,System,json,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import set_precision
G=Rhino.Geometry;W=Path('.//artifacts/south-gf-2f-curved-stairs-20261127');J=json.loads((W/'final-report.json').read_text());F=Rhino.FileIO.File3dm.Read(J['path']);a=json.loads((W/'stairs-plan.json').read_text())['assemblies']['grand-3F'];polys={c['id']:set_precision(Polygon(c['outer'],c['holes']),.00001)for c in a['cells']};foot=unary_union(list(polys.values()));terminal=[]
for c in a['cells']:
 if c['id']not in a['terminal_cells']:continue
 p=polys[c['id']]
 for v,w in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
  edge=LineString([v,w])
  if edge.length>500 and abs(edge.intersection(foot.boundary).length-edge.length)<.001:terminal.append({'outer':[[*v,c['z']],[*w,c['z']],[*w,5400],[*v,5400],[*v,c['z']]],'holes':[]})
assert len(terminal)==4

def face(f):
 cs=[G.PolylineCurve([G.Point3d(*p)for p in ring])for ring in[f['outer']]+f.get('holes',[])];bs=G.Brep.CreatePlanarBreps(System.Array[G.Curve](cs),.001);assert len(bs)==1 and bs[0].IsValid;return bs[0]
body=G.Brep.JoinBreps([face(f)for f in a['faces']+terminal],.001);assert body and all(b.IsValid and not b.IsSolid for b in body)
side=[]
for f in a['side_faces']:
 v,w=f['outer'][:2];edge=LineString([v[:2],w[:2]]);mid=edge.interpolate(.5,normalized=True)
 if any(LineString([t['outer'][0][:2],t['outer'][1][:2]]).distance(mid)<.001 for t in terminal):continue
 side.append(face(f))
side=G.Brep.JoinBreps(side,.001);assert side
for b in side:
 area=G.AreaMassProperties.Compute(b).Area;b.MergeCoplanarFaces(.001);assert b.IsValid and abs(G.AreaMassProperties.Compute(b).Area-area)<1
old=[r for r in J['added']if r['key']=='grand-3F'and r['role']in['stair_body','stair_side_panel']];updates=[];dropped=[]
for role,parts in [('stair_body',body),('stair_side_panel',side)]:
 rows=[r for r in old if r['role']==role];template=F.Objects.FindId(System.Guid(rows[0]['id'])).Attributes.Duplicate()
 for i,b in enumerate(parts):
  if i<len(rows):sid=System.Guid(rows[i]['id']);attrs=F.Objects.FindId(sid).Attributes.Duplicate();assert F.Objects.Delete(sid);row=rows[i]
  else:
   attrs=template.Duplicate();attrs.ObjectId=System.Guid.NewGuid();sid=attrs.ObjectId;row={**rows[0],'id':str(sid),'name':rows[0]['name']+'-补充'+str(i)};attrs.Name=row['name'];J['added'].append(row)
  assert F.Objects.AddBrep(b,attrs)==sid;updates.append({'id':str(sid),'role':role})
 for row in rows[len(parts):]:assert F.Objects.Delete(System.Guid(row['id']));dropped.append(row['id'])
J['added']=[r for r in J['added']if r['id']not in dropped]
for group in J['groups']:
 group['ids']=[sid for sid in group['ids']if sid not in dropped]
 if 'grand-3F_楼梯_'in group['name']:
  group['ids']=list({r['id']for r in J['added']if r['key']=='grand-3F'and r['role']in['stair_body','stair_side_panel','stair_tread_finish']})
 group['count']=len(group['ids'])
path=W/'20261127-GF升板弧形楼梯及楼板梯坡更新-第5次修改.3dm';assert F.Write(str(path),8);J['validated_checkpoint']=J['path'];J['path']=str(path);J['objects']=F.Objects.Count;J['grand_terminal_fixed']={'leading_edges':4,'height':350,'nonleading_313mm_endcaps_remain_side_panels':True};(W/'final-report.json').write_text(json.dumps(J,ensure_ascii=False,indent=2));(W/'grand-terminal-qa.json').write_text(json.dumps({'passed':True,'terminal_faces':terminal,'body_parts':len(body),'side_parts':len(side),'updates':updates,'dropped':dropped},ensure_ascii=False,indent=2))
# Update this task's already-open GUI document by exactGUID; other model objects stay untouched.
D=Rhino.RhinoDoc.FromRuntimeSerialNumber(268435460)
for item in updates:
 sid=System.Guid(item['id']);o=F.Objects.FindId(sid)
 if D.Objects.FindId(sid):assert D.Objects.Replace(sid,o.Geometry)
 else:assert D.Objects.Add(o.Geometry,o.Attributes)==sid
for sid in dropped:
 if D.Objects.FindId(System.Guid(sid)):D.Objects.Delete(System.Guid(sid),True)
print({'body_parts':len(body),'side_parts':len(side),'terminal_faces':len(terminal),'objects':F.Objects.Count,'added':len(J['added'])})
