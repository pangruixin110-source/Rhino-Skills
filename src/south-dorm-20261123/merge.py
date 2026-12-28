import Rhino,System,json,os,collections
G=Rhino.Geometry;R='.//artifacts/south-dorm-20261123/';F=json.load(open(R+'floor-report.json'));P=json.load(open(R+'parts-report.json'));H=json.load(open(R+'handrail-report.json'));B=json.load(open(R+'gh-bake-report.json'));assert not H['failures']and B['reopen_solve_passed'];out=Rhino.FileIO.File3dm.Read(F['path']);base=Rhino.FileIO.File3dm.Read(R+'base.3dm');added=[];removed=[];moved=[];oldcores={('3F','3406'),('3F','3407-N02'),('4F','N01'),('4F','N02'),('5F','N01'),('5F','N02')}
for o in list(out.Objects):
 a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');fl=a.GetUserString('AIFloor');zone=a.GetUserString('BuildingZone');core=a.GetUserString('StairCore');sid=str(a.ObjectId)
 clear=(zone=='Dormitory'and fl in ['3F','4F','5F','6F']and role in ['wall_solid','door_plane','sliding_door_leaf','window_plane'])or((fl,core)in oldcores and role in ['stair_solid','stair_handrail','stair_handrail_path','stair_guardrail'])
 if clear:assert out.Objects.Delete(a.ObjectId);removed.append({'id':sid,'role':role,'floor':fl,'core':core});continue
 if zone=='Dormitory'and role=='railing_plane'and fl in ['4F','5F','6F']:
  dz={'4F':-200,'5F':-400,'6F':-600}[fl];g=o.Geometry.Duplicate();g.Transform(G.Transform.Translation(0,0,dz));assert out.Objects.Delete(a.ObjectId);a.SetUserString('HeightRevision','20261123-dorm-only');a.SetUserString('FloorBase',str({'4F':12200,'5F':15800,'6F':19400}[fl]));a.SetUserString('FloorHeight','3600');out.Objects.Add(g,a);moved.append({'id':sid,'dz':dz,'floor':fl,'role':role})
def groups(src):
 remap={}
 for g in src.AllGroups:
  d=next((x for x in out.AllGroups if x.Id==g.Id),None)
  if d is None:
   g.Name='20261123-宿舍-'+(g.Name or'Group')+'-'+str(g.Id)[:8];out.AllGroups.Add(g);d=next(x for x in out.AllGroups if x.Id==g.Id)
  remap[g.Index]=d.Index
 return remap
for path in [P['path'],H['path'],B['path']]:
 src=Rhino.FileIO.File3dm.Read(path);gr=groups(src)
 for o in src.Objects:
  a=o.Attributes.Duplicate();role=a.GetUserString('AIRole');target={'wall_solid':'建-墙-砖','stair_solid':'建-楼梯','stair_handrail':'扶手','stair_handrail_path':'扶手','stair_guardrail':'扶手栏杆'}[role];a.LayerIndex=next(l.Index for l in out.Layers if l.FullPath=='AI建模::'+target);oldgs=list(a.GetGroupList()or[]);a.RemoveFromAllGroups()
  for index in oldgs:
   if index in gr:a.AddToGroup(gr[index])
  a.SetUserString('BuildingZone','Dormitory');a.SetUserString('AIRun','south-dorm-20261123')
  if role=='wall_solid':a.SetUserString('Openings','24 swing,2 double swing,9 sliding,1 baseline shaft door;2 stair windows;no leaves/glass')
  out.Objects.Add(o.Geometry.Duplicate(),a);added.append({'id':str(a.ObjectId),'role':role,'floor':a.GetUserString('AIFloor'),'core':a.GetUserString('StairCore')})
# Floor changes were already isolated to the exact dorm footprint in the preceding validated stage.
for r in F['new']:added.append({'id':r['id'],'role':r['role'],'floor':r['floor'],'core':None})
for r in F['changes']:
 for sid in r['kept_teaching_ids']:added.append({'id':sid,'role':r['role'],'floor':r['floor'],'kept_teaching':True})
path=R+'20261123-宿舍标准层及独立层高重建-第2次修改.3dm';assert not os.path.exists(path);assert out.Write(path,8)
report={'source':R+'base.3dm','full':path,'gh':B['gh_path'],'added':added,'removed':removed,'floor_changes':F['changes'],'moved':moved,'preserved_3F_slab':True,'dorm_floor_z':{'3F':8600,'4F':12200,'5F':15800,'6F':19400,'RF':23000},'teaching_unchanged':True,'rail_posts':B['post_count']};json.dump(report,open(R+'build-report.json','w'),ensure_ascii=False,indent=2);result={'path':path,'removed_roles':dict(collections.Counter(r['role']for r in removed)),'added_roles':dict(collections.Counter(r['role']for r in added)),'moved_balcony_rails':len(moved),'rail_posts':B['post_count']}
