import Rhino, System, json, math, importlib.util, collections
from System.Drawing import Color
from pathlib import Path
G=Rhino.Geometry
R=Path('.//artifacts/south-sports-dorm-20261202')
work=R/'revision2'
P=json.loads((work/'dorm-build-plan.json').read_text())
assert not P['doors_unresolved']
source=json.loads((R/'publication.json').read_text())
original=json.loads((R/'source-model.json').read_text())
F=Rhino.FileIO.File3dm.Read(source['path'])
original_doc=Rhino.FileIO.File3dm.Read(original['path'])
assert F and original_doc
spec=importlib.util.spec_from_file_location('solid',str(Path.home()/'.codex/skills/rhino-planar-solids/scripts/planar_solids.py'))
solid=importlib.util.module_from_spec(spec);spec.loader.exec_module(solid)
T=.01
report={'new':[],'removed':[],'walls':[],'slabs':[],'stair_sets':[],'furniture':P['stats']['furniture']}
layers={l.FullPath:l for l in F.Layers}
dorm=layers['AI建模::宿舍']
def layer(full,color=(165,156,146)):
 if full in layers:return layers[full]
 parent,_,name=full.rpartition('::')
 l=Rhino.DocObjects.Layer();l.Id=System.Guid.NewGuid();l.ParentLayerId=layers[parent].Id;l.Name=name;l.Color=Color.FromArgb(*color)
 F.Layers.Add(l);layers[full]=next(k for k in F.Layers if k.Id==l.Id)
 return layers[full]
root=dorm.FullPath
furn_root=layer(root+'::家具及设备')
role_to_layer={
 'wall_solid':('墙体',(209,208,201)), 'door_solid':('门',(118,85,66)),
 'window_simple':('窗',(93,162,183)), 'stair_solid':('楼梯',(182,178,168)),
 'stair_handrail':('扶手',(78,85,93)), 'stair_guardrail':('楼梯栏杆',(78,85,93)),
 'balcony_rail':('阳台栏杆',(111,122,132))}
def add(g,fl,role,name,template=None,dest=None,meta=None):
 assert g.IsValid,(fl,role,name,g.IsValidWithLog())
 if isinstance(g,G.Brep) and role not in ('balcony_rail','sports_marking_band'):
  assert g.IsSolid and not (g.DuplicateNakedEdgeCurves(True,True) or []),(fl,role,name)
  if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 a=template.Duplicate() if template is not None else Rhino.DocObjects.ObjectAttributes()
 a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+name;a.WireDensity=-1
 if dest is not None:a.LayerIndex=dest.Index
 elif role in role_to_layer:
  n,c=role_to_layer[role];a.LayerIndex=layer(root+'::'+n,c).Index
 a.ObjectColor=Color.FromArgb(74,126,149) if role=='window_simple' else a.ObjectColor
 if role=='window_simple':a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromObject
 for k,v in {'AIRun':'south-sports-dorm-20261202','AIRole':role,'AIFloor':fl,'BuildingZone':'Dormitory','SourceCADMailUID':186,'Revision':'20261202-02',**(meta or {})}.items():a.SetUserString(k,str(v))
 sid=F.Objects.AddBrep(g,a);assert sid!=System.Guid.Empty
 report['new'].append(dict(id=str(sid),floor=fl,role=role,name=name))
 return sid
def polygon_curve(ps,z):
 # Remove consecutive coincident vertices while retaining true corner positions.
 points=[]
 for x,y in ps:
  q=G.Point3d(x,y,z)
  if not points or q.DistanceTo(points[-1])>1e-7:points.append(q)
 c=G.PolylineCurve(points)
 assert c.IsValid and c.IsClosed
 return c
def face(poly,z):
 return solid.create_planar_cap(poly,z,T)[0]
def vol(g):
 v=G.VolumeMassProperties.Compute(g,True,False,False,False)
 assert v
 return abs(v.Volume)
def prism(poly,lo,hi):
 b=face(poly,lo)
 g=b.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d(0,0,lo),G.Point3d(0,0,hi)),True)
 assert g and g.IsValid and g.IsSolid
 if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
 expect=G.AreaMassProperties.Compute(b).Area*(hi-lo)
 assert abs(vol(g)-expect)<max(1,expect*1e-7)
 return g
def box(x0,y0,x1,y1,z0,z1):
 assert x1>x0 and y1>y0 and z1>z0
 return G.BoundingBox(G.Point3d(x0,y0,z0),G.Point3d(x1,y1,z1)).ToBrep()
def bbox_overlap(a,b):
 return all(min(a.Max[i],b.Max[i])-max(a.Min[i],b.Min[i])>T for i in range(3))
def subtract(g,cut):
 if not bbox_overlap(g.GetBoundingBox(True),cut.GetBoundingBox(True)):return [g],0
 hit=G.Brep.CreateBooleanIntersection(g,cut,T)
 if not hit:return [g],0
 v=sum(vol(b) for b in hit)
 if v<1:return [g],0
 remainder=list(G.Brep.CreateBooleanDifference(g,cut,T) or [])
 v0=vol(g);remain=sum(vol(b) for b in remainder)
 assert abs(v0-remain-v)<max(45,v0*1e-6),(vol(g),v,remain)
 assert all(b.IsValid and b.IsSolid for b in remainder)
 return remainder,v
def solid_as_brep(o):
 g=o.Geometry
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 assert isinstance(g,G.Brep) and g.IsSolid
 return g
previous=json.loads((R/'dorm-report.json').read_text())
slabids={o['source'] for o in P['slabs'] }
original_by={str(o.Attributes.ObjectId):o for o in original_doc.Objects}
report['manual_apron_repairs']=[]
report['prior_balcony_rails_removed']=0
def remove(oid):
 assert F.Objects.Delete(oid)
 report['removed'].append(str(oid))
for row in previous['new']:
 o=F.Objects.FindId(System.Guid(row['id']))
 assert o
 if row['role']=='balcony_rail':
  remove(o.Attributes.ObjectId);report['prior_balcony_rails_removed']+=1
 elif row['role'].startswith('slab_') and o.Attributes.GetUserString('SlabFrom') in slabids:
  remove(o.Attributes.ObjectId)
manual=[]
for o in F.Objects:
 a=o.Attributes
 if F.Layers[a.LayerIndex].FullPath!='宿舍2::阳台构件':continue
 g=o.Geometry.ToBrep() if isinstance(o.Geometry,G.Extrusion) else o.Geometry
 if isinstance(g,G.Brep) and g.IsSolid:
  manual.append(dict(id=a.ObjectId,template=a.Duplicate(),pieces=[g.DuplicateBrep()],removed_volume=0))
def try_union(pieces):
 if len(pieces)<2:return pieces
 result=list(G.Brep.CreateBooleanUnion(pieces,T) or [])
 if not result or len(result)>=len(pieces):return pieces
 if not all(g.IsValid and g.IsSolid for g in result):return pieces
 if abs(sum(vol(g) for g in result)-sum(vol(g) for g in pieces))>max(2,sum(vol(g) for g in pieces)*1e-8):return pieces
 for g in result:g.MergeCoplanarFaces(T)
 return result
D=json.loads((work/'drops-plan.json').read_text())
def cut_all(pieces,cut):
    new=[];deducted=0
    for g in pieces:
        rem, v=subtract(g,cut)
        new.extend(rem);deducted+=v
    return new,deducted
def trim_manual(cuts):
    for m in manual:
        for cut in cuts:
            m['pieces'],v=cut_all(m['pieces'],cut)
            m['removed_volume']+=v
def shell(row):
    bands=row['stage'];faces=[]
    for level in bands['levels']:
        for p in level['polygons']:
            for ring in [p['outer'],*p['holes']]:
                c=polygon_curve(ring,level['z0'])
                for seg in c.DuplicateSegments():
                    faces.append(G.Surface.CreateExtrusion(seg,G.Vector3d(0,0,level['z1']-level['z0'])).ToBrep())
    for cap in bands['caps']:
        for p in cap['polygons']:faces.append(face(p,cap['z']))
    gs=list(G.Brep.JoinBreps(faces,T) or [])
    assert len(gs)==1 and gs[0].IsValid and gs[0].IsSolid, (row['z'],[(g.IsValid,g.IsSolid) for g in gs])
    g=gs[0]
    if g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
    g.MergeCoplanarFaces(T)
    g.Transform(G.Transform.Translation(*row['origin'],row['z']))
    expected=bands['expected_volume']
    assert abs(vol(g)-expected)<max(5,expected*1e-7)
    return g
# Remove only the dormant section of the original compound 3F teaching/dormitory plate.
# Preserve its exact geometry in the buffered-out teaching zones.
shared_original=original_by[D['shared']]
shared_parts=[solid_as_brep(shared_original)]
for p in D['shared_trim']:
    cut=prism(p,8100,8605)
    shared_parts,_=cut_all(shared_parts,cut)
report['retained_3f_teaching']=[]
for g in shared_parts:
    sid=add(g,'3F','slab_solid_120_shared','共用楼板教学区余部',shared_original.Attributes,
            meta={'BuildingZone':'CAD-continuous-region'})
    report['retained_3f_teaching'].append(str(sid))
for fl,row in D['levels'].items():
    z=row['z']; g=shell(row)
    # Existing slab-height aprons must not fill the 200 mm lowered balcony.
    for m in manual:
        if not m['pieces'] or abs(m['pieces'][0].GetBoundingBox(True).Max.Z-z)>.01:continue
        for p in row['drop']:
            m['pieces'],v=cut_all(m['pieces'],prism(p,z-200,z+10))
            m['removed_volume']+=v
    trim_manual([g])
    sid=add(g,fl,'dorm_slab_150','宿舍连续楼板-阳台降200',dest=layers[root+'::楼板'],
            meta={'SlabThickness':150,'BalconyDrop':200,'FloorTop':z,'BalconyTop':z-200})
    report['slabs'].append(dict(floor=fl,lo=z-350,hi=z,ids=[str(sid)],role='dorm_slab_150',volume=vol(g)))
for poly in D['roof']:
    g=prism(poly,22850,23000)
    sid=add(g,'RF','dorm_slab_150','宿舍屋面板150',dest=layers[root+'::楼板'],meta={'SlabThickness':150,'FloorTop':23000})
    report['slabs'].append(dict(floor='RF',lo=22850,hi=23000,ids=[str(sid)],role='dorm_slab_150',volume=vol(g)))
for m in manual:
    if not m['removed_volume']:continue
    o=F.Objects.FindId(m['id'])
    old_attributes=o.Attributes.Duplicate()
    old_id=str(m['id'])
    volume0=vol(solid_as_brep(o))
    assert abs(sum(vol(g) for g in m['pieces'])+m['removed_volume']-volume0)<max(50,volume0*1e-6)
    remove(m['id'])
    new_ids=[]
    for g in m['pieces']:
        att=old_attributes.Duplicate();att.ObjectId=System.Guid.NewGuid()
        att.SetUserString('SouthSlabRepairSource',old_id)
        sid=F.Objects.AddBrep(g,att);assert sid!=System.Guid.Empty
        report['new'].append(dict(id=str(sid),floor='宿舍',role='protected_apron_remainder',name='旧阳台构件非重叠余部'))
        new_ids.append(str(sid))
    report['manual_apron_repairs'].append(dict(old_id=old_id,new_ids=new_ids,overlap_mm3=m['removed_volume'],before_mm3=volume0))
# Existing sports region geometry keeps its original upper face and exact boundary.
sport=json.loads((R/'sports-report.json').read_text())
for row in sport['new']:
    if row['role']!='sports_slab_region':continue
    o=F.Objects.FindId(System.Guid(row['id']))
    a=o.Attributes.Duplicate();g=o.Geometry.DuplicateBrep()
    bb=g.GetBoundingBox(True); z=bb.Max.Z
    pf=G.Plane(G.Point3d(0,0,z),G.Vector3d.ZAxis)
    assert g.Transform(G.Transform.Scale(pf,1,1,150/(z-bb.Min.Z)))
    assert abs(g.GetBoundingBox(True).Min.Z-(z-150))<.01
    add(g,row['floor'],'sports_slab_region',row['name'],a,meta={'BuildingZone':'Teaching','SlabThickness':150})
    remove(a.ObjectId)
# Pair the equipment moves with their own bay. Reuse one anchored 850×350 mm definition.
acname='宿舍空调机位-850x350'
aclayer=layers[root+'::家具及设备::空调机位']
base=box(-425,-175,425,175,150,720)
axis=G.Plane(G.Point3d(0,-173,430),G.Vector3d(0,-1,0))
fan=G.Cylinder(G.Circle(axis,180),17).ToBrep(True,True)
unit=G.Brep.CreateBooleanUnion([base,fan],T)
assert unit and len(unit)==1 and unit[0].IsValid and unit[0].IsSolid
def block_definition(file,li):
    a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li
    a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromParent
    adddef=next(m for m in file.InstanceDefinitions.GetType().GetMethods() if m.Name=='Add' and len(m.GetParameters())==5 and m.GetParameters()[3].ParameterType==System.Type.GetType('Rhino.Geometry.GeometryBase, RhinoCommon'))
    idx=adddef.Invoke(file.InstanceDefinitions,System.Array[System.Object]([acname,'宿舍标准空调外机，基点在板面、机位中心',G.Point3d.Origin,unit[0].DuplicateBrep(),a]))
    assert idx>=0
    return idx
idx=block_definition(F,0)
report['equipment']={'ac_definition':acname,'ac':[],'cabinets':[]}
for row in previous['new']:
    if row['role']!='furniture' or row['name'] not in ('空调机位','阳台柜'):continue
    o=F.Objects.FindId(System.Guid(row['id']))
    a=o.Attributes.Duplicate()
    if row['name']=='阳台柜':
        g=o.Geometry.DuplicateBrep();assert g.Transform(G.Transform.Translation(0,0,-200))
        sid=add(g,row['floor'],'furniture','阳台储物箱',a,meta={'FurnitureType':'阳台柜','BalconyDrop':200})
        report['equipment']['cabinets'].append(dict(old=row['id'],new=str(sid),floor=row['floor']))
    remove(a.ObjectId)
for fl,row in D['levels'].items():
    z=row['z']-200
    for q in D['furniture']:
        if q['kind']!='空调机位':continue
        x0,y0,x1,y1=q['bbox'];x,y=(x0+x1)/2,(y0+y1)/2
        assert abs(x1-x0-850)<.1 and abs(y1-y0-350)<.1
        rot=G.Transform.Rotation(System.Math.PI if y>95000 else 0,G.Vector3d.ZAxis,G.Point3d.Origin)
        xf=G.Transform.Translation(x,y,z)*rot
        a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=aclayer.Index;a.ObjectId=System.Guid.NewGuid();a.Name=fl+'-'+acname
        for k,v in dict(AIRun='south-sports-dorm-20261202',Revision='20261202-02',AIRole='dorm_ac_block',AIFloor=fl,BuildingZone='Dormitory',BalconyDrop=200,SupportElevation=z,BlockName=acname).items():a.SetUserString(k,str(v))
        sid=F.Objects.AddInstanceObject(idx,xf,a);assert sid!=System.Guid.Empty
        report['new'].append(dict(id=str(sid),floor=fl,role='dorm_ac_block',name=acname))
        report['equipment']['ac'].append(dict(id=str(sid),floor=fl,base=[x,y,z]))
assert len(report['equipment']['ac'])==36 and len(report['equipment']['cabinets'])==36
asset=Rhino.FileIO.File3dm();asset.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters
l=Rhino.DocObjects.Layer();l.Name='宿舍空调机位';l.Id=System.Guid.NewGuid();l.Color=Color.FromArgb(160,169,175)
asset.Layers.Add(l)
ii=block_definition(asset,0)
asset_att=Rhino.DocObjects.ObjectAttributes();asset_att.LayerIndex=0
assert asset.Objects.AddInstanceObject(ii,G.Transform.Identity,asset_att)!=System.Guid.Empty
asset_path=work/'宿舍空调机位-850x350.3dm'
assert not asset_path.exists() and asset.Write(str(asset_path),8)
(work/'build-progress.json').write_text(json.dumps({'phase':'slabs and equipment','aprons':len(report['manual_apron_repairs'])}))

sports=layers['AI建模::运动场分区']
M=json.loads((work/'markings-plan.json').read_text())
report['markings']={}
for fl,z in [('GF',-4495),('2F',5416)]:
 v=M[fl]
 lay=layer(sports.FullPath+'::'+fl+' 双线场地标线',(244,243,219))
 area=0
 for i,p in enumerate(v['polygons']):
  parts=G.Brep.CreatePlanarBreps(polygon_curve(p['outer'],z),T)
  assert parts and len(parts)==1,(fl,i,'marking outer ring')
  g=parts[0]
  for ring in p['holes']:
   assert g.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[polygon_curve(ring,z)]) is not None,(fl,i,'marking inner ring')
  g.Compact()
  assert g.IsValid,(fl,i,'marking cap',g.IsValidWithLog())
  for x,y in p['hole_probes']:
   ok,u,vv=g.Faces[0].ClosestPoint(G.Point3d(x,y,z))
   assert ok and g.Faces[0].IsPointOnFace(u,vv)!=G.PointFaceRelation.Interior,(fl,i,x,y)
  aa=G.AreaMassProperties.Compute(g).Area
  assert abs(aa-p['area'])<max(.1,p['area']*1e-7),(fl,i,aa,p['area'])
  area+=aa
  aid=add(g,fl,'sports_marking_band','场地双线标线 '+str(i+1),dest=lay,meta={'BuildingZone':'Teaching','MarkingSource':'CAD paired boundaries; single strokes offset 25mm'})
 assert abs(area-v['area_mm2'])<max(1,area*1e-7),(fl,area,v['area_mm2'])
 report['markings'][fl]=dict(bands=len(v['polygons']),area_mm2=area,cad_items=v['included'],existing_track_lines=len(v['already_on_model']),uncovered_on_deck=v['missing'],elevation=z)
 assert not v['missing']
target=work/'candidate-v2.3dm'
assert not target.exists() and F.Write(str(target),8)
(work/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
result={'candidate':str(target),'removed':len(report['removed']),'added':len(report['new']),'balcony_rails_removed':report['prior_balcony_rails_removed'],'aprons_affected':len(report['manual_apron_repairs']),'markings':report['markings']}
