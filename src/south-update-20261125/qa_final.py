import Rhino,System,json,collections,math
G=Rhino.Geometry;R='.//artifacts/south-update-20261125/';J=json.load(open(R+'final-report.json'));BR=json.load(open(R+'building-report.json'));P=json.load(open(R+'new-plan.json'));S=json.load(open(R+'slab-report.json'));src=Rhino.FileIO.File3dm.Read(R+'base.3dm');f=Rhino.FileIO.File3dm.Read(J['path']);old={str(o.Attributes.ObjectId):o for o in src.Objects};new={str(o.Attributes.ObjectId):o for o in f.Objects};changed=set(BR['removed_ids'])|{r['old_id']for r in S['changes']};props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity'];fail=[];unchanged=0;protected=0;dorm=0;oldstairs=0

def attrs(a):
 u=a.GetUserStrings();return{'props':[str(getattr(a,k))for k in props],'users':{k:u[k]for k in u.AllKeys},'color':a.ObjectColor.ToArgb(),'groups':list(a.GetGroupList()or[])}
def require(ok,kind,data):
 if not ok:fail.append({'kind':kind,'data':data})
def vol(b):return G.VolumeMassProperties.Compute(b,True,False,False,False).Volume
for sid,o in old.items():
 if sid in changed:continue
 n=new.get(sid)
 if n is None:fail.append({'kind':'unrelated missing','id':sid});continue
 same=o.Geometry.DataCRC(0)==n.Geometry.DataCRC(0)
 if not same and isinstance(o.Geometry,G.InstanceReferenceGeometry)and isinstance(n.Geometry,G.InstanceReferenceGeometry):same=o.Geometry.ParentIdefId==n.Geometry.ParentIdefId and all(o.Geometry.Xform[i,k]==n.Geometry.Xform[i,k]for i in range(4)for k in range(4))
 require(same,'unrelated geometry',sid);require(attrs(o.Attributes)==attrs(n.Attributes),'unrelated attributes',sid);unchanged+=1;layer=src.Layers[o.Attributes.LayerIndex].FullPath;protected+=layer.startswith('本人建模');dorm+=layer.startswith('AI建模::宿舍');oldstairs+=o.Attributes.GetUserString('AIRole')=='stair_solid'
for l in src.Layers:
 n=next(ll for ll in f.Layers if ll.Id==l.Id)
 require(all(getattr(l,k)==getattr(n,k)for k in['Name','ParentLayerId','IsVisible','IsLocked','LinetypeIndex','RenderMaterialIndex','PlotWeight'])and l.Color.ToArgb()==n.Color.ToArgb()and l.PlotColor.ToArgb()==n.PlotColor.ToArgb(),'original layer changed',l.FullPath)
require(protected==274 and dorm==359 and oldstairs==172,'protected counts',[protected,dorm,oldstairs])
for l in f.Layers:require(not(l.Color.R>180 and l.Color.G>150 and l.Color.B<100),'yellow layer',l.FullPath)
wallby=collections.defaultdict(list);wallcount=0;arcfaces=0
for sid in BR['walls']:
 o=new[sid];b=o.Geometry;a=o.Attributes;wallcount+=1;require(b.IsValid and b.IsSolid and not b.DuplicateNakedEdgeCurves(True,True),'wall closed',sid);arcfaces+=sum(not ff.IsPlanar(.01)for ff in b.Faces);bb=b.GetBoundingBox(True);fl=a.GetUserString('AIFloor');require(bb.Min.Z>=P[fl]['z']-.01 and bb.Max.Z<=P[fl]['wall_top']+.01,'wall floor/top bounds',[fl,sid,bb.Min.Z,bb.Max.Z]);wallby[fl].append((b,bb))
# Full-height window bands can legitimately separate a sill from its lintel. Verify the combined component, not each disconnected body, spans the intended storey.
component_bounds={}
for sid in BR['walls']:
 o=new[sid];a=o.Attributes;key=(a.GetUserString('AIFloor'),a.GetUserString('WallComponent'));bb=o.Geometry.GetBoundingBox(True)
 if key not in component_bounds:component_bounds[key]=G.BoundingBox.Empty
 component_bounds[key].Union(bb)
for (fl,ci),bb in component_bounds.items():require(abs(bb.Min.Z-P[fl]['z'])<.01 and abs(bb.Max.Z-P[fl]['wall_top'])<.01,'component floor/top',[fl,ci,bb.Min.Z,bb.Max.Z])
def inside(fl,point):
 p=G.Point3d(*point)
 return any(b.IsPointInside(p,.001,True)for b,bb in wallby[fl]if bb.Min.X-.01<=p.X<=bb.Max.X+.01 and bb.Min.Y-.01<=p.Y<=bb.Max.Y+.01 and bb.Min.Z-.01<=p.Z<=bb.Max.Z+.01)
byguid={o.Attributes.ObjectId:o for o in f.Objects};defs={d.Id:d for d in f.AllInstanceDefinitions}
def bounds(g,xf=G.Transform.Identity):
 if isinstance(g,G.InstanceReferenceGeometry):
  bb=G.BoundingBox.Empty
  for sid in defs[g.ParentIdefId].GetObjectIds():bb.Union(bounds(byguid[sid].Geometry,xf*g.Xform))
  return bb
 h=g.Duplicate();h.Transform(xf);return h.GetBoundingBox(True)
openingchecks=0
for idx,r in enumerate(BR['panels']):
 o=new[r['id']];g=o.Geometry;require(isinstance(g,G.InstanceReferenceGeometry),'panel block',r['id']);bb=bounds(g);require(abs(bb.Min.Z-r['bottom'])<.01 and abs(bb.Max.Z-r['top'])<.01,'panel height',r);a,b=r['points'];fl=r['floor'];x=(a[0]+b[0])/2;y=(a[1]+b[1])/2;role=r['role'];zz=r['bottom'];probes=[]
 if role=='window_plane':
  probes=[([x,y,(r['bottom']+r['top'])/2],False,'opening'),([x,y,r['top']+20],True,'lintel')]
  if r['bottom']>P[fl]['z']+.01:probes.append(([x,y,r['bottom']-20],True,'sill'))
  require(r['width']<=600.01 and r['width']>.01,'window600 module',r)
 else:
  lo,hi=P[fl]['door_depths'][r['span']]['range'];dx=b[0]-a[0];dy=b[1]-a[1];ll=math.hypot(dx,dy);nx=-dy/ll;ny=dx/ll
  for n in[lo+min(10,(hi-lo)/4),(lo+hi)/2,hi-min(10,(hi-lo)/4)]:
   xx=x+nx*n;yy=y+ny*n;probes.extend([([xx,yy,zz+10],False,'threshold'),([xx,yy,zz+2190],False,'doorheadbelow'),([xx,yy,zz+2210],True,'doorheadabove')])
 for point,expected,label in probes:require(inside(fl,point)==expected,'opening material',[fl,r['id'],role,label,point,expected]);openingchecks+=1
 if idx%300==0:json.dump({'panels_checked':idx,'total':len(BR['panels']),'failures':len(fail)},open(R+'qa-progress.json','w'))
# Check ordinary slab changes against the exact retained top boundary and volume ratio, apart from the shared3F transition.
for r in S['changes']:
 if r['floor']=='3F':continue
 if r['old_role']=='slab_structure_100':require(not r['new_ids'],'ordinary old structure retained',r)
 else:
  require(len(r['new_ids'])==1,'slab count',r);b=new[r['new_ids'][0]].Geometry;bb=b.GetBoundingBox(True);require(b.IsValid and b.IsSolid and abs(bb.Max.Z-r['old_top'])<.01 and abs(bb.Max.Z-bb.Min.Z-120)<.01,'slab thickness or elevation',r);require(abs(vol(b)-r['old_volume']*.6)<max(1,r['old_volume']*1e-6),'slab volume',r)
# Shared3F dormitory material remains the exact old200+100 section, including its original apertures.
zonefile=Rhino.FileIO.File3dm.Read('.//artifacts/south-dorm-20261123/宿舍分区及洞口切体-最终.3dm');zone=next(iter(zonefile.Objects)).Geometry;shared=[]
for r in S['changes']:
 if r['floor']!='3F':continue
 ov=sum(abs(vol(g))for g in G.Brep.CreateBooleanIntersection(old[r['old_id']].Geometry,zone,.01)or[]);nv=sum(abs(vol(g))for sid in r['new_ids']for g in G.Brep.CreateBooleanIntersection(new[sid].Geometry,zone,.01)or[]);require(abs(ov-nv)<max(1,ov*1e-6),'3F dorm shared section',[ov,nv]);shared.append({'role':r['old_role'],'old_volume':ov,'new_volume':nv})
# Saved grand stair top/material probes use the independent target tread elevations.
GP=json.load(open(R+'grand-plan.json'));gb=next(new[a['id']].Geometry for a in J['added']if a['role']=='stair_solid');require(gb.IsValid and gb.IsSolid and not gb.DuplicateNakedEdgeCurves(True,True),'grand stair solid','grand');require(all(ff.IsPlanar(.01)for ff in gb.Faces),'grand planar','grand');basis=GP['basis'];stairchecks=0
# Representative points were written offline to avoid reusing Rhino face centroids at boundaries.
for row in json.load(open(R+'grand-probes.json')):
 s,t=row['point'];x=basis['O'][0]+basis['U'][0]*s+basis['V'][0]*t;y=basis['O'][1]+basis['U'][1]*s+basis['V'][1]*t;z=row['top']
 for dz,expected in[(-1,True),(1,False)]:require(gb.IsPointInside(G.Point3d(x,y,z+dz),.001,True)==expected,'grand tread height',[row,dz]);stairchecks+=1
# Room air must also have no cancelling horizontal membranes at ANY stage height.
room_face_checks=0;seen=set()
for row in json.load(open(R+'room-probes.json')):
 fl=row['floor'];x,y,_=row['point'];key=(fl,x,y)
 if key in seen:continue
 seen.add(key)
 for b,bb in wallby[fl]:
  if not(bb.Min.X<=x<=bb.Max.X and bb.Min.Y<=y<=bb.Max.Y):continue
  for face in b.Faces:
   fb=face.GetBoundingBox(True)
   if fb.Max.Z-fb.Min.Z>.0001 or not(fb.Min.X<=x<=fb.Max.X and fb.Min.Y<=y<=fb.Max.Y):continue
   p=G.Point3d(x,y,fb.Center.Z);ok,u,v=face.ClosestPoint(p);covered=ok and face.PointAt(u,v).DistanceTo(p)<.001 and face.IsPointOnFace(u,v)==G.PointFaceRelation.Interior
   require(not covered,'room horizontal membrane',[fl,x,y,fb.Center.Z]);room_face_checks+=1
rails=0;posts=0
for a in J['added']:
 o=new[a['id']];g=o.Geometry
 if a['role']=='stair_handrail':require(g.IsValid and g.IsSolid and not g.DuplicateNakedEdgeCurves(True,True),'new handrail solid',a);rails+=1
 if a['role']=='stair_guardrail':require(g.IsValid and g.IsClosed,'new rail mesh',a);posts+=g.Vertices.Count//80
require(rails==3 and posts==740,'railing counts',[rails,posts]);require(json.load(open(R+'gh-bake-report.json'))['reopen_solve_passed'],'GH reopen','GH')
result={'passed':not fail,'path':J['path'],'unrelated_objects_geometry_attributes_unchanged':unchanged,'protected_本人建模':protected,'protected_宿舍':dorm,'old_stair_solids_unchanged':oldstairs,'wall_solids':wallcount,'true_curved_wall_faces':arcfaces,'door_blocks':sum(r['role']=='door_plane'for r in BR['panels']),'window_blocks':sum(r['role']=='window_plane'for r in BR['panels']),'window_opening_spans':sum(len(p['window_axes'])for p in P.values()),'new_block_definitions':len(BR['block_definitions']),'opening_material_checks':openingchecks,'shared3F_dorm_volume_checks':shared,'room_horizontal_face_checks':room_face_checks,'room_air_probes':len(seen),'grand_stair_solids':1,'grand_stair_checks':stairchecks,'new_handrails':rails,'new_rail_posts':posts,'failures':fail};json.dump(result,open(R+'qa-report.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in result.items()if k!='failures'}
