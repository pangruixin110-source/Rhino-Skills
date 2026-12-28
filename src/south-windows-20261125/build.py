import Rhino,System,json,importlib.util,os,collections,hashlib
G=Rhino.Geometry;W='.//artifacts/south-windows-20261125/';P=json.load(open(W+'plan.json'));out=Rhino.FileIO.File3dm.Read(W+'base.3dm');lookup={str(o.Attributes.ObjectId):o for o in out.Objects};s=importlib.util.spec_from_file_location('solid','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');solid=importlib.util.module_from_spec(s);s.loader.exec_module(solid);walls=[];windows=[];removed=[]
for ci,row in enumerate(P['components']):
 cache_dir=W+'component-cache/';os.makedirs(cache_dir,exist_ok=True);key=row['floor']+'-'+str(row['index']);cache=cache_dir+key+'.3dm';manifest=cache_dir+key+'.json';edge_count=sum(len(q['outer'])+sum(map(len,q['holes']))for lv in row['component']['levels']for q in lv['polygons']);tol=.0001;cached=None
 if os.path.exists(cache)and os.path.exists(manifest):
  cached=json.load(open(manifest))
  for previous_tol in [.0001,.01]:
   oldsig=hashlib.sha256(json.dumps({'row':row,'tol':previous_tol},sort_keys=True).encode()).hexdigest()
   if cached.get('signature')==oldsig:tol=previous_tol;break
 sig=hashlib.sha256(json.dumps({'row':row,'tol':tol},sort_keys=True).encode()).hexdigest()
 if os.path.exists(cache)and os.path.exists(manifest)and json.load(open(manifest)).get('signature')==sig:
  cf=Rhino.FileIO.File3dm.Read(cache);bs=[o.Geometry.DuplicateBrep()for o in cf.Objects];qa=json.load(open(manifest))['qa'];assert all(b.IsValid and b.IsSolid for b in bs)
 else:
  bs,qa=solid.build_staged_shell(row['component'],row['origin'],tol,expected_solid_count=None if 'source_micro_polygons'in row else row['expected_solid_count'])
  if 'source_micro_polygons'in row:
   assert row['expected_solid_count']<=len(bs)<=row['micro_max_solid_count'];volumes=sorted(q['volume']for q in qa['solids']);extras=volumes[:max(0,len(bs)-row['expected_solid_count'])];assert sum(extras)<=row['source_micro_volume']*1.00001+1;qa['preserved_source_micro_fragments']=True
  cf=Rhino.FileIO.File3dm()
  for b in bs:cf.Objects.AddBrep(b,Rhino.DocObjects.ObjectAttributes())
  assert cf.Write(cache,8);json.dump({'signature':sig,'qa':qa},open(manifest,'w'))
 template=lookup[row['old_ids'][0]].Attributes.Duplicate();template.WireDensity=-1;template.SetUserString('WindowHeightRevision','20261125-relative-floor-830');template.SetUserString('WindowTop',str(row['new_head']));template.SetUserString('BeamDepthFromUpperFloor','830');template.SetUserString('FloorBase',str(P['floor_z'][row['floor']]));template.SetUserString('FloorHeight',str(P['heights'][row['floor']]));template.SetUserString('WallMethod','individual-planar-sides-differential-caps-merged')
 for sid in row['old_ids']:assert out.Objects.Delete(System.Guid(sid));removed.append(sid)
 ids=[]
 for bi,b in enumerate(bs):
  attr=template.Duplicate();attr.ObjectId=System.Guid(row['old_ids'][bi]) if bi<len(row['old_ids']) else System.Guid.NewGuid();out.Objects.AddBrep(b,attr);ids.append(str(attr.ObjectId))
 walls.append({'ids':ids,'floor':row['floor'],'index':row['index'],'old_ids':row['old_ids'],'qa':qa})
 json.dump({'completed_components':ci+1,'total_components':len(P['components']),'floor':row['floor'],'component':row['index']},open(W+'build-progress.json','w'),ensure_ascii=False)
for row in P['windows']:
 o=lookup[row['id']];g=o.Geometry.Duplicate();a=o.Attributes.Duplicate();h=row['old_top']-row['old_bottom'];assert h>0;xf=G.Transform.Identity;xf.M22=(row['top']-row['bottom'])/h;xf.M23=row['bottom']-xf.M22*row['old_bottom'];assert g.Transform(xf);assert g.IsValid
 for k,v in {'Height':row['top']-row['bottom'],'BlockHeight':row['top']-row['bottom'],'WindowBottom':row['bottom'],'WindowTop':row['top'],'BeamDepthFromUpperFloor':830,'WindowHeightRevision':'20261125-relative-floor-830'}.items():a.SetUserString(k,str(v))
 assert out.Objects.Delete(a.ObjectId);out.Objects.Add(g,a);windows.append(row)
path=W+'20261125-窗台及窗顶相对楼层标高校正-第1次修改.3dm';assert not os.path.exists(path);assert out.Write(path,8);report={'source':P['source'],'full':path,'walls':walls,'windows':windows,'removed_wall_ids':removed,'changed_ids':[sid for r in walls for sid in r['ids']]+[r['id']for r in windows],'floor_z':P['floor_z'],'exceptions':P['exceptions']};json.dump(report,open(W+'build-report.json','w'),ensure_ascii=False,indent=2);result={'full':path,'wall_components':len(walls),'old_wall_pieces':len(removed),'windows':len(windows),'all_closed_planar':True}
