import Rhino,System,json,os,ast
G=Rhino.Geometry;R='.//artifacts/south-stairs-all-20261118/';P=json.load(open(R+'all-plan-final.json'));J=json.load(open(R+'build-report.json'));f=Rhino.FileIO.File3dm.Read(J['path']);li=next(l.Index for l in f.Layers if l.FullPath=='AI建模::建-楼梯');run='south-stairs-all-20261118';new=[]
tree=ast.parse(open(R+'build_all.py').read());defs=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]);exec(compile(defs,'build_all_helpers','exec'));rows=[]
for land in P['top_landings']:
 fl=land['floor'];b=extrude(land['polygon'],land['z']-300,land['z']);bb=b.GetBoundingBox(True);parts=[b]
 for o in list(f.Objects):
  at=o.Attributes
  if at.GetUserString('AIFloor')!=fl or at.GetUserString('AIRole')not in ['slab_finish_200','slab_structure_100']:continue
  g=o.Geometry;cb=g.GetBoundingBox(True)
  if cb.Max.Z<=bb.Min.Z or cb.Min.Z>=bb.Max.Z or cb.Max.X<=bb.Min.X or cb.Min.X>=bb.Max.X or cb.Max.Y<=bb.Min.Y or cb.Min.Y>=bb.Max.Y:continue
  cut=g.DuplicateBrep();xf=G.Transform.Identity;xf.M22=2000/(cb.Max.Z-cb.Min.Z);xf.M23=land['z']-xf.M22*(cb.Max.Z+cb.Min.Z)/2;assert cut.Transform(xf)
  if cut.SolidOrientation==G.BrepSolidOrientation.Inward:cut.Flip()
  ps=[]
  for p in parts:
   try:res=difference(p,cut)
   except Exception:
    common=G.Brep.CreateBooleanIntersection(p,cut,.01);pv=abs(G.VolumeMassProperties.Compute(p).Volume);iv=sum(abs(G.VolumeMassProperties.Compute(x).Volume)for x in (common or []))
    if abs(iv-pv)<max(100,pv*.00001):res=[]
    else:raise Exception('Landing clip '+land['key']+' '+str((pv,iv)))
   ps.extend(res)
  parts=ps
  if not parts:break
 a=next(a for a in P['assemblies']if a['key']==land['key']);ids=[]
 for g in parts:
  if abs(G.VolumeMassProperties.Compute(g).Volume)<1000:continue
  ids.append(add(g,a,a['key'],'入口平台'))
 asb=next(x for x in J['assemblies']if x['key']==land['key']);asb['ids']+=ids;rows.append({'key':land['key'],'new_ids':ids,'already_supported_by_existing_floor':not ids})
if new:
 path=R+'20261118-全楼楼梯开洞及局部降板-第3次修改.3dm';assert not os.path.exists(path);assert f.Write(path,8);J['path']=path;J['new_stair_ids']+=new
J['entry_landing_review']=rows;J['exceptions']=P['exceptions'];json.dump(J,open(R+'build-report.json','w'),ensure_ascii=False,indent=2);result={'new_landing_solids':len(new),'reviews':rows,'path':J['path']};json.dump(result,open(R+'entry-landings.json','w'),ensure_ascii=False,indent=2)
