import Rhino,System,json,hashlib,collections,shutil
from pathlib import Path
G=Rhino.Geometry
R=Path('.//artifacts/south-sports-dorm-20261202')
W=R/'revision3'
src=json.loads((R/'revision2/publication.json').read_text());candidate=W/'final-candidate-v3.3dm'
report=json.loads((W/'build-report.json').read_text())
plan=json.loads((W/'wall-plan.json').read_text())
roofplan=json.loads((W/'roof-plan.json').read_text())
prior=json.loads((R/'revision2/build-report.json').read_text())
dorm=json.loads((R/'dorm-build-plan.json').read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(src['path'])==src['sha256']
a=Rhino.FileIO.File3dm.Read(src['path']);b=Rhino.FileIO.File3dm.Read(str(candidate))
assert b.ArchiveVersion==80
old={str(o.Attributes.ObjectId):o for o in a.Objects}
new={str(o.Attributes.ObjectId):o for o in b.Objects}
assert old.keys()-new.keys()==set(report['removed'])
assert new.keys()-old.keys()=={o['id'] for o in report['new']}
cnt=collections.Counter();fail=[]
def confirm(yes,k,v=None):
 cnt[k]+=1
 if not yes:fail.append([k,v])
def attr(at):
 u=at.GetUserStrings()
 return at.LayerIndex,at.Name,at.Mode,at.ObjectColor.ToArgb(),at.ColorSource,at.MaterialIndex,at.MaterialSource,at.LinetypeIndex,at.WireDensity,list(at.GetGroupList() or []),{k:u[k] for k in u.AllKeys}
for sid in old.keys()&new.keys():
 o,n=old[sid],new[sid];g,h=o.Geometry,n.Geometry
 same=g.DataCRC(0)==h.DataCRC(0)
 if not same and isinstance(g,G.InstanceReferenceGeometry) and isinstance(h,G.InstanceReferenceGeometry):
  same=g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,j]==h.Xform[i,j] for i in range(4) for j in range(4))
 confirm(same and attr(o.Attributes)==attr(n.Attributes),'unchanged objects',sid)
la={l.Id:l.DataCRC(0) for l in a.Layers};lb={l.Id:l.DataCRC(0) for l in b.Layers}
confirm(la==lb,'original layers')
defs=lambda f:{str(d.Id):(d.Name,list(d.GetObjectIds())) for d in f.AllInstanceDefinitions}
confirm(defs(a)==defs(b),'block definitions')
def solid(g):return g.IsValid and g.IsSolid and not (g.DuplicateNakedEdgeCurves(True,True) or [])
def pt(g,x,y,z):
 return g.IsPointInside(G.Point3d(x,y,z),.005,True)
roof=new[report['roof']['id']].Geometry
bbox=roof.GetBoundingBox(True);vol=G.VolumeMassProperties.Compute(roof).Volume
confirm(solid(roof) and abs(bbox.Max.Z-23000)<.01 and abs(bbox.Min.Z-22850)<.01 and abs(vol-roofplan['area']*150)<max(5,vol*1e-7),'roof thickness, outline and volume')
for x,y in [(83000,100500),(99000,100500)]:
 confirm(not pt(roof,x,y,22925),'roof stair openings',[x,y])
for x in [81600+i*500 for i in range(32)]:
 confirm(pt(roof,x,86268.77,22925) and not pt(roof,x,86264.77,22925),'south roof coverage and edge',x)
for x in [85100,88100,91100,94200,97100]:
 confirm(pt(roof,x,103364.77,22925) and not pt(roof,x,103368.77,22925),'north roof coverage and edge',x)
slabs={q['floor']:new[q['ids'][0]].Geometry for q in prior['slabs'] if q['floor']!='RF'}
slabs['RF']=roof
for row in report['walls']:
 fl=row['floor']; g=new[row['id']].Geometry;q=plan[fl];z=q['z']
 upper=slabs[{'3F':'4F','4F':'5F','5F':'6F','6F':'RF'}[fl]]
 local=slabs[fl]
 confirm(solid(g) and abs(abs(G.VolumeMassProperties.Compute(g).Volume)-q['stage']['expected_volume'])<max(5,row['volume']*1e-7),'closed wall and volume',fl)
 for key,plane,board in [('under_low',z-200,local),('under_high',z,local),('top_low',z+3250,upper),('top_high',z+3450,upper)]:
  for x,y in q[key]:
   bot=key.startswith('under_')
   wprobe=plane+2 if bot else plane-2;bprobe=plane-2 if bot else plane+2
   # Some wall footprint is adjacent to a genuine opening in the slab.
   # Check every wall section; require floor contact where the measured slab exists.
   w1=pt(g,x,y,wprobe);w0=pt(g,x,y,bprobe)
   confirm(w1 and not w0,'wall silhouette follows slab',[fl,key,x,y])
   if key!='under_high' or pt(board,x,y,bprobe):
    confirm(pt(board,x,y,bprobe) and not pt(board,x,y,wprobe),'wall and slab contact without overlap',[fl,key,x,y])
 for typ,items in [('door',dorm['doors']),('window',dorm['windows'])]:
  for idx,item in enumerate(items):
   p0,p1=item['a'],item['b'];x=(p0[0]+p1[0])/2;y=(p0[1]+p1[1])/2
   probes=[(25,False),(1090,False),(2190,False),(2240,True)] if typ=='door' else [(1100,True),(1260,False),(2300,False),(2430,True)]
   for off,wanted in probes:confirm(pt(g,x,y,z+off)==wanted,'door and window opening',[typ,fl,idx,off])
for item in report['roof']['manual']:
 v=sum(abs(G.VolumeMassProperties.Compute(new[k].Geometry).Volume) for k in item['remainder'])
 confirm(abs(v+item['removed_volume']-item['old_volume'])<max(50,item['old_volume']*1e-6),'manual roof remainder volume',item)
out=dict(passed=not fail,archive_version=80,checks=dict(cnt),failures=fail,roof=report['roof'])
(W/'qa-combined.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
result={**out,'failures':fail[:12],'failure_count':len(fail)}
if not fail:
 target=Path(src['path']).with_name('20261202-运动场分区及宿舍重建-第3次修改-Rhino8.3dm')
 with candidate.open('rb') as i,target.open('xb') as o:shutil.copyfileobj(i,o,1024*1024)
 assert sha(candidate)==sha(target)
 info=dict(path=str(target),archive_version=80,passed=True,bytes=target.stat().st_size,sha256=sha(target))
 (W/'publication.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
 result['publication']=info
