import Rhino,System,json,collections,math
G=Rhino.Geometry;R='.//artifacts/south-allfloor-preprocess-20261201/';BR=json.load(open(R+'building-report-v2.json'));P=json.load(open(R+'solid-plan-axis-clipped.json'));src=Rhino.FileIO.File3dm.Read(doc.Path);f=Rhino.FileIO.File3dm.Read(BR['path']);old={str(o.Attributes.ObjectId):o for o in src.Objects};new={str(o.Attributes.ObjectId):o for o in f.Objects};changed=set(BR['removed_ids']);props=['LayerIndex','Name','Mode','ColorSource','MaterialIndex','MaterialSource','LinetypeIndex','PlotWeight','PlotWeightSource','PlotColorSource','WireDensity'];fail=[];unchanged=0;protected=0;dorm=0;oldstairs=0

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
  probes=[([x,y,zz+10],False,'threshold'),([x,y,zz+2190],False,'doorheadbelow'),([x,y,zz+2210],True,'doorheadabove')]
 for point,expected,label in probes:require(inside(fl,point)==expected,'opening material',[fl,r['id'],role,label,point,expected]);openingchecks+=1
 if idx%300==0:json.dump({'panels_checked':idx,'total':len(BR['panels']),'failures':len(fail)},open(R+'qa-progress.json','w'))

require(not (changed & set(new)), 'removed IDs',len(changed & set(new)))
old_definitions={d.Id:d for d in src.AllInstanceDefinitions}
for did,d in old_definitions.items():
 require(did in defs and list(d.GetObjectIds())==list(defs[did].GetObjectIds()),'old block definition',str(did))
depth_checks=0
room_checks=0
for fl,role,*values in json.load(open(R+'air-checks.json')):
 if role=='axis_unresolved':
  require(False,'opening axis unresolved',[fl,*values])
  continue
 x,y=values
 plan=P[fl]
 if role=='room':
  for solid,bb in wallby[fl]:
   if not (bb.Min.X<=x<=bb.Max.X and bb.Min.Y<=y<=bb.Max.Y):continue
   for face in solid.Faces:
    fb=face.GetBoundingBox(True)
    if fb.Max.Z-fb.Min.Z>.0001 or not (fb.Min.X<=x<=fb.Max.X and fb.Min.Y<=y<=fb.Max.Y):continue
    pt=G.Point3d(x,y,fb.Center.Z)
    ok,u,v=face.ClosestPoint(pt)
    covered=ok and face.PointAt(u,v).DistanceTo(pt)<.001 and face.IsPointOnFace(u,v)==G.PointFaceRelation.Interior
    require(not covered,'room horizontal membrane',[fl,x,y,fb.Center.Z])
    room_checks+=1
  continue
 bottom,top=(plan['z'],plan['z']+2200) if role=='door' else (plan['window_sill'],plan['window_head'])
 for z,expected in [(bottom+10,False),((bottom+top)/2,False),(top-10,False),(top+10,True)]+([(bottom-10,True)] if bottom>plan['z']+.01 else []):
  require(inside(fl,[x,y,z])==expected,'opening depth material',[fl,role,x,y,z,expected])
  depth_checks+=1
result={'passed':not fail,'path':BR['path'],'unrelated_objects_geometry_attributes_unchanged':unchanged,'protected_personal':protected,'protected_dorm':dorm,'wall_solids':wallcount,'curved_faces':arcfaces,'doors':BR['counts']['door_plane'],'windows':BR['counts']['window_plane'],'opening_material_checks':openingchecks,'depth_checks':depth_checks,'room_face_checks':room_checks,'failures':fail}
json.dump(result,open(R+'qa-optimized-cad.json','w'),ensure_ascii=False,indent=2)
result={k:v for k,v in result.items() if k!='failures'}
