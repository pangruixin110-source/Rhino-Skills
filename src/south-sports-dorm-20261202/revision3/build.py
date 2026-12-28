import Rhino, System, json, math, importlib.util, collections
from System.Drawing import Color
from pathlib import Path
G=Rhino.Geometry
R=Path('.//artifacts/south-sports-dorm-20261202')
work=R/'revision3'
P=json.loads((R/'revision2/dorm-build-plan.json').read_text())
assert not P['doors_unresolved']
source=json.loads((R/'revision2/publication.json').read_text())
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
 for k,v in {'AIRun':'south-sports-dorm-20261202','AIRole':role,'AIFloor':fl,'BuildingZone':'Dormitory','SourceCADMailUID':186,'Revision':'20261202-03',**(meta or {})}.items():a.SetUserString(k,str(v))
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
import hashlib
pp=Path(source['path'])
assert hashlib.sha256(pp.read_bytes()).hexdigest()==source['sha256']
plan=json.loads((work/'wall-plan.json').read_text())
roof_plan=json.loads((work/'roof-plan.json').read_text())
v2=json.loads((R/'revision2/build-report.json').read_text())
dorm_original=json.loads((R/'dorm-report.json').read_text())
def delete(oid):
    assert F.Objects.Delete(oid)
    report['removed'].append(str(oid))
for row in dorm_original['new']:
    if row['role']!='wall_solid':continue
    obj=F.Objects.FindId(System.Guid(row['id']))
    assert obj and obj.Attributes.GetUserString('BuildingZone')=='Dormitory'
    template=obj.Attributes.Duplicate()
    fl=row['floor']; item=plan[fl]
    g=shell(item)
    aid=add(g,fl,'wall_solid','宿舍墙-随降板与上层板底',template,
            meta={'SlabBottomStep':200,'FloorBase':item['z'],'CeilingProfile':'wall shaped to slab contact'})
    delete(template.ObjectId)
    report['walls'].append(dict(floor=fl,old=row['id'],id=str(aid),volume=vol(g)))
roof_ref=next(q for q in v2['slabs'] if q['floor']=='RF')
assert len(roof_ref['ids'])==1
prev=F.Objects.FindId(System.Guid(roof_ref['ids'][0]));a=prev.Attributes.Duplicate()
assert len(roof_plan['outline'])==1
roof=prism(roof_plan['outline'][0],22850,23000)
sid=add(roof,'RF','dorm_slab_150','宿舍屋面板-标准层轮廓',a,
        meta={'SlabThickness':150,'FloorTop':23000,'CADOutline':'standard floor partition wall ends'})
delete(a.ObjectId)
report['roof']=dict(id=str(sid),area=roof_plan['area'],thickness=150,manual=[])
# Both manual roof items are full-footprint extrusions with the same
# projected plate area, not a perimeter-only parapet. Replace them as roof pieces.
for text_id in ['974f0cfb-3adb-4a7a-8b5d-c058f53e6380','8f2563ea-d696-46c5-a205-cf97bef090f8']:
    obj=F.Objects.FindId(System.Guid(text_id))
    a0=obj.Attributes.Duplicate()
    assert F.Layers[a0.LayerIndex].FullPath=='宿舍2'
    g0=solid_as_brep(obj);bb=g0.GetBoundingBox(True)
    old_volume=vol(g0)
    area=old_volume/(bb.Max.Z-bb.Min.Z)
    assert abs(area-327080000)<30 and bb.Min.Z>=22700-.01
    delete(a0.ObjectId)
    report['roof']['manual'].append(dict(source=text_id,remainder=[],old_volume=old_volume,removed_volume=old_volume,
                                        projected_plate_area=area,replaced_as_full_plate=True))
out=work/'final-candidate-v3.3dm'
assert not out.exists() and F.Write(str(out),8)
(work/'build-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
result={'path':str(out),'walls':report['walls'],'roof':report['roof']}
