import Rhino,json,hashlib,collections
from pathlib import Path
G=Rhino.Geometry
R=Path('.//artifacts/south-sports-dorm-20261202')
W=R/'revision2'
P=json.loads((R/'publication.json').read_text())
Q=json.loads((R/'source-model.json').read_text())
M=json.loads((W/'build-report.json').read_text())
candidate=W/'candidate-v2.3dm'
target=Path(P['path']).with_name('20261202-运动场分区及宿舍重建-第2次修改-Rhino8.3dm')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(P['path'])==P['sha256'] and sha(Q['path'])==Q['sha256']
a=Rhino.FileIO.File3dm.Read(P['path'])
b=Rhino.FileIO.File3dm.Read(str(candidate))
assert b and b.ArchiveVersion==80
old={str(o.Attributes.ObjectId):o for o in a.Objects}
new={str(o.Attributes.ObjectId):o for o in b.Objects}
rows={row['id']:row for row in M['new']}
assert old.keys()-new.keys()==set(M['removed'])
unexpected=(new.keys()-old.keys())-rows.keys()
assert len(unexpected)==1 and all(new[k].Attributes.Mode==Rhino.DocObjects.ObjectMode.InstanceDefinitionObject for k in unexpected),unexpected
assert rows.keys()<=new.keys()
fail=[];checks=collections.Counter()
def check(cond,k,v=None):
 checks[k]+=1
 if not cond:fail.append([k,v])
def attr(att):
 u=att.GetUserStrings()
 return att.LayerIndex,att.Name,att.Mode,att.ObjectColor.ToArgb(),att.ColorSource,att.MaterialIndex,att.MaterialSource,att.LinetypeIndex,att.WireDensity,list(att.GetGroupList() or []),{k:u[k] for k in u.AllKeys}
protected=collections.Counter()
for sid in old.keys()&new.keys():
 ob,nb=old[sid],new[sid]
 g,h=ob.Geometry,nb.Geometry
 same=g.DataCRC(0)==h.DataCRC(0)
 if not same and isinstance(g,G.InstanceReferenceGeometry) and isinstance(h,G.InstanceReferenceGeometry):
  same=g.ParentIdefId==h.ParentIdefId and all(g.Xform[i,j]==h.Xform[i,j] for i in range(4) for j in range(4))
 check(same and attr(ob.Attributes)==attr(nb.Attributes),'untouched objects',sid)
 path=a.Layers[ob.Attributes.LayerIndex].FullPath
 if path.startswith(('本人建模','宿舍2')):protected[path.split('::')[0]]+=1
actual_layers={l.Id:l.DataCRC(0) for l in b.Layers}
for l in a.Layers:check(actual_layers.get(l.Id)==l.DataCRC(0),'existing layers',l.FullPath)
defs=lambda f:{str(d.Id):(d.Name,list(d.GetObjectIds())) for d in f.AllInstanceDefinitions}
da,db=defs(a),defs(b)
check(all(db.get(k)==v for k,v in da.items()),'existing block definitions')
acdef=[(k,v) for k,v in db.items() if v[0]==M['equipment']['ac_definition']]
check(len(acdef)==1 and len(db)-len(da)==1,'single standard AC definition',acdef)
slabs=collections.defaultdict(list)
for row in M['slabs']:
 for sid in row['ids']:
  g=new[sid].Geometry
  slabs[row['floor']].append((g,g.GetBoundingBox(True)))
 for sid in row['ids']:
  g=new[sid].Geometry
  check(g.IsValid and g.IsSolid and not(g.DuplicateNakedEdgeCurves(True,True) or []),'closed slab',[row['floor'],sid])
 if row['floor']!='3F':check(len(row['ids'])==1,'one continuous slab per layer',[row['floor'],row['role']])
def inside(parts,x,y,z):
 p=G.Point3d(x,y,z)
 return any(bb.Min.X<=x<=bb.Max.X and bb.Min.Y<=y<=bb.Max.Y and bb.Min.Z<z<bb.Max.Z and g.IsPointInside(p,.005,True) for g,bb in parts)
south=86266.77292689;north=103366.77292689
north_drop=102816.833669;south_drop=86816.833655
levels={'3F':8600,'4F':12200,'5F':15800,'6F':19400}
for fl,z in levels.items():
 parts=slabs[fl]
 for x in [81600+250*i for i in range(64)]:
  for y in [south+2,south+20,86530,south_drop-2]:
   for offset,expected in [(-202,True),(-275,True),(-348,True),(-198,False),(-352,False)]:
    check(inside(parts,x,y,z+offset)==expected,'south dropped slab and thickness',[fl,x,y,z+offset,expected])
  for y in [86980,87090,87130,87400,87780,87830,88000,88600,90500]:
   for offset,expected in [(-2,True),(-75,True),(-148,True),(-152,False)]:
    check(inside(parts,x,y,z+offset)==expected,'south main slab continuity and thickness',[fl,x,y,z+offset,expected])
  check(inside(parts,x,86890,z-175),'south continuous step web',[fl,x])
  check(not inside(parts,x,south-2,z-240),'south wall end limit',[fl,x])
 for x in [85100,88100,91100,94200,97100]:
  for y,offset,expected in [(north-2,-240,True),(north+2,-240,False),(north_drop+2,-198,False),
                            (north_drop+2,-348,True),(north_drop+2,-352,False),(102750,-175,True),
                            (102650,-148,True),(102650,-152,False)]:
   check(inside(parts,x,y,z+offset)==expected,'north drop web and wall end',[fl,x,y,z+offset,expected])
 for x,y in [(81450,95100),(99000,100500),(83000,100500)]:
  if x<82000 or fl!='3F':check(not inside(parts,x,y,z-40),'shaft or stair void',[fl,x,y])
roof=next(q for q in M['slabs'] if q['floor']=='RF')
bg=new[roof['ids'][0]].Geometry.GetBoundingBox(True)
check(abs(bg.Max.Z-bg.Min.Z-150)<.01 and abs(bg.Max.Z-23000)<.01,'roof 150 mm')
for sid,row in rows.items():
 if row['role']=='sports_slab_region':
  bg=new[sid].Geometry.GetBoundingBox(True)
  check(abs(bg.Max.Z-bg.Min.Z-150)<.01 and abs(bg.Max.Z-({'GF':-4500,'2F':5400}[row['floor']]))<.01,'sport 150 mm plate',row)
for ac in M['equipment']['ac']:
 ob=new[ac['id']];g=ob.Geometry
 x,y,z=ac['base']
 check(isinstance(g,G.InstanceReferenceGeometry) and len(acdef)==1 and str(g.ParentIdefId)==acdef[0][0],'AC block instance',[ac])
 check(abs(g.Xform.M23-z)<.01 and abs(z-(levels[ac['floor']]-200))<.01 and inside(slabs[ac['floor']],x,y,z-2) and not inside(slabs[ac['floor']],x,y,z+2),'AC anchors at lowered slab',[ac])
for c in M['equipment']['cabinets']:
 o=old[c['old']].Geometry.GetBoundingBox(True)
 n=new[c['new']].Geometry.GetBoundingBox(True)
 check(abs(n.Min.Z-o.Min.Z+200)<.01 and abs(n.Max.Z-o.Max.Z+200)<.01 and abs(n.Min.Z-(levels[c['floor']]-200))<.01 and inside(slabs[c['floor']],n.Center.X,n.Center.Y,n.Min.Z-2),'cabinet lowered 200',[c])
m=json.loads((W/'markings-plan.json').read_text())
for fl,row in M['markings'].items():
 gs=[new[k].Geometry for k,x in rows.items() if x['floor']==fl and x['role']=='sports_marking_band']
 area=sum(G.AreaMassProperties.Compute(g).Area for g in gs)
 check(abs(area-row['area_mm2'])<max(1,area*1e-7),'marking area',fl)
 for g in gs:
  bb=g.GetBoundingBox(True)
  check(g.IsValid and abs(bb.Min.Z-row['elevation'])<.01 and abs(bb.Max.Z-row['elevation'])<.01,'marking dimensions',fl)
 check(not m[fl]['missing'],'CAD marking coverage',fl)
balance=[]
for row in M['manual_apron_repairs']:
 kept=sum(abs(G.VolumeMassProperties.Compute(new[k].Geometry).Volume) for k in row['new_ids'])
 check(abs(kept+row['overlap_mm3']-row['before_mm3'])<max(55,row['before_mm3']*1e-6),'apron volume balance',row['old_id'])
 for sid in row['new_ids']:
  g=new[sid].Geometry
  for ss,bb in [v for lst in slabs.values() for v in lst]:
   gg=g.GetBoundingBox(True)
   if not all(min(gg.Max[i],bb.Max[i])-max(gg.Min[i],bb.Min[i])>.01 for i in range(3)):continue
   inter=G.Brep.CreateBooleanIntersection(g,ss,.01) or []
   v=sum(abs(G.VolumeMassProperties.Compute(j).Volume) for j in inter)
   check(v<30,'apron and plate non-overlap',[sid,v])
check(not any(o.Attributes.GetUserString('AIRun')=='south-sports-dorm-20261202' and o.Attributes.GetUserString('AIRole')=='balcony_rail' for o in b.Objects),'no generated balcony rails')
summary=dict(passed=not fail,archive_version=b.ArchiveVersion,checks=dict(checks),failures=fail,changed=len(M['removed']),new=len(rows),untouched=sum(1 for sid in old.keys()&new.keys()),protected=dict(protected),air_conditioners=len(M['equipment']['ac']),storage_boxes=len(M['equipment']['cabinets']),slab_thickness_mm=150,balcony_drop_mm=200,markings=M['markings'],prior_balcony_rails_removed=M['prior_balcony_rails_removed'])
(W/'qa-combined.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
result={**summary,'failures':fail[:24],'failure_count':len(fail)}
if not fail:
 with candidate.open('rb') as inp,target.open('xb') as out:
  import shutil
  shutil.copyfileobj(inp,out,1024*1024)
 assert sha(candidate)==sha(target)
 payload={'path':str(target),'archive_version':80,'passed':True,'bytes':target.stat().st_size,'sha256':sha(target)}
 (W/'publication.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2))
 result['publication']=payload
