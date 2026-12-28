import Rhino,System,json,collections,os
from System.Drawing import Color
G=Rhino.Geometry;W='.//artifacts/south-dorm-fix-20261123/';R='.//artifacts/south-dorm-20261123/';P=json.load(open(R+'wall-plan.json'));S=json.load(open(R+'survey.json'));out=Rhino.FileIO.File3dm.Read(W+'base.3dm');proto=next(iter(Rhino.FileIO.File3dm.Read(W+'wall-prototype.3dm').Objects)).Geometry.DuplicateBrep();oldlayers=list(out.Layers);parent=next(l for l in oldlayers if l.FullPath=='AI建模');l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();l.ParentLayerId=parent.Id;l.Name='宿舍';l.Color=Color.LightGray;out.Layers.Add(l);dormparent=next(l for l in out.Layers if l.Name=='宿舍');layerids={};layerrows=[]
rolemap={'wall_solid':('墙体','建-墙-砖'),'door_plane':('门','建-门'),'sliding_door_leaf':('门','建-门'),'window_plane':('窗','建-窗'),'stair_solid':('楼梯','建-楼梯'),'stair_handrail':('扶手','扶手'),'stair_handrail_path':('扶手轨道','扶手'),'stair_guardrail':('楼梯栏杆','扶手栏杆'),'railing_plane':('阳台栏杆','建-三维-栏杆'),'column_solid':('柱','建-柱-砼'),'floor_finish':('楼板','0-楼板线'),'floor_structure':('楼板','0-楼板线')}
def layer(name,src):
 if name in layerids:return layerids[name]
 old=next(l for l in oldlayers if l.FullPath=='AI建模::'+src);new=Rhino.DocObjects.Layer();new.CopyAttributesFrom(old);new.Id=System.Guid.NewGuid();new.ParentLayerId=dormparent.Id;new.Name=name;out.Layers.Add(new);actual=next(l for l in out.Layers if l.Id==new.Id);layerids[name]=actual.Index;return actual.Index
for name,src in rolemap.values():layer(name,src)
changed=[];walls=[];additions=[]
for o in list(out.Objects):
 a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor');core=a.GetUserString('StairCore');zone=a.GetUserString('BuildingZone');isDorm=(zone=='Dormitory' or str(core or'').startswith('DORM-') or(fl=='2F'and core in ['2302','2305']))and out.Layers[a.LayerIndex].FullPath.startswith('AI建模::')
 if not isDorm:continue
 if role not in rolemap:
  if 'floor' in str(role) or 'slab' in str(role):target=layer('楼板','0-楼板线')
  elif 'column' in str(role):target=layer('柱','建-柱-砼')
  else:raise ValueError('Unclassified dorm role '+str(role))
 else:target=layer(*rolemap[role])
 g=o.Geometry.Duplicate();oldLayer=a.LayerIndex;a.LayerIndex=target
 if role=='wall_solid' and fl in ['3F','4F','5F','6F']:
  g=proto.DuplicateBrep();z={'3F':8600,'4F':12200,'5F':15800,'6F':19400}[fl];g.Transform(G.Transform.Translation(P['model_origin'][0],P['model_origin'][1],z));a.WireDensity=-1;a.SetUserString('WallMethod','individual-planar-side-faces-merged-coplanar');a.SetUserString('Openings','36 doors/2 windows per floor;9 sliding groups with two CAD leaves restored');walls.append(str(a.ObjectId))
 assert out.Objects.Delete(a.ObjectId);out.Objects.Add(g,a);changed.append({'id':str(a.ObjectId),'role':role,'floor':fl,'old_layer_index':oldLayer,'layer':out.Layers[target].FullPath})
assert len(walls)==4
for fl,z in [('3F',8600),('4F',12200),('5F',15800),('6F',19400)]:
 for d in P['doors']:
  if d['type']!='sliding':continue
  leaves=[s for s in S['leaves']if '/'.join(s['path'])==d['key']and s.get('closed')];assert len(leaves)==2
  for i,s in enumerate(leaves):
   pts=[G.Point3d(x-P['cad_origin'][0]+P['model_origin'][0],y-P['cad_origin'][1]+P['model_origin'][1],z)for x,y,_ in s['points']];c=G.PolylineCurve(pts);cap=G.Brep.CreatePlanarBreps(c,.01);assert cap and len(cap)==1;g=cap[0].Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,2200)),True);g.MergeCoplanarFaces(.01)
   if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
   assert g.IsValid and g.IsSolid;a=Rhino.DocObjects.ObjectAttributes();a.ObjectId=System.Guid.NewGuid();a.LayerIndex=layerids['门'];a.WireDensity=-1;a.Name=fl+'-宿舍-阳台推拉门-'+str(len(additions)+1)
   for k,v in {'AIRun':'south-dorm-fix-20261123','AIRole':'sliding_door_leaf','BuildingZone':'Dormitory','AIFloor':fl,'DoorGroupKey':d['key'],'SourceCADLeaf':s['id'],'DoorHeight':2200,'FloorBase':z,'LeafNumber':i+1,'MailUID':173}.items():a.SetUserString(k,str(v))
   out.Objects.AddBrep(g,a);additions.append({'id':str(a.ObjectId),'floor':fl,'group':d['key'],'leaf':i+1})
assert len(additions)==72
path=W+'20261123-宿舍图层墙体及推拉门修正-第1次修改.3dm';assert not os.path.exists(path);assert out.Write(path,8)
report={'full':path,'walls':walls,'changed_attributes':changed,'added':additions,'layers':{k:out.Layers[v].FullPath for k,v in layerids.items()},'source':W+'base.3dm'};json.dump(report,open(W+'build-report.json','w'),ensure_ascii=False,indent=2);result={'full':path,'walls':len(walls),'new_sliding_leaves':len(additions),'dorm_layer_objects':len(changed)+len(additions),'roles':dict(collections.Counter(r['role']for r in changed))}
