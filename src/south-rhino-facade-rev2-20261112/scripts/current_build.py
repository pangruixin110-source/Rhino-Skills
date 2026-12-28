BATCH=700
import Rhino,System,json,os,time
from System.Drawing import Color
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';plans=json.load(open(r+'edge-plan.json'));color=Color.FromArgb(190,105,65);run='south-facade-edge-20261112';statepath=r+'build-state.json';state=json.load(open(statepath)) if os.path.exists(statepath) else {'done':[],'created_ids':[],'removed_ids':[],'results':[],'failures':[]};done=set(state['done'])
for l in doc.Layers:
 if l.FullPath=='AI建模::立面' or l.FullPath.startswith('AI建模::立面::'):l.Color=color;l.CommitChanges()
# Source instance geometry uses ColorFromParent; setting instance ColorFromLayer removes SU object overrides.
for x in plans:
 o=doc.Objects.FindId(System.Guid(x['original_id']))
 if o:
  a=o.Attributes.Duplicate();a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer;a.ObjectColor=color;doc.Objects.ModifyAttributes(o,a,True)
def layer(floor,zone):
 path='AI建模::立面::'+('宿舍' if zone=='Dormitory' else '教学楼')+'::'+floor+'::板边修正';parent=System.Guid.Empty
 for name in path.split('::'):
  l=next((v for v in doc.Layers if v.ParentLayerId==parent and v.Name==name),None)
  if l is None:
   z=Rhino.DocObjects.Layer();z.Name=name;z.ParentLayerId=parent;z.Color=color;idx=doc.Layers.Add(z);assert idx>=0;l=doc.Layers[idx]
  parent=l.Id
 return l.Index
def polygons(geo):
 t=geo['type'];c=geo.get('coordinates',[])
 if t=='Polygon':return [c] if c else []
 if t=='MultiPolygon':return c
 if t=='GeometryCollection':return [p for g in geo.get('geometries',[]) for p in polygons(g)]
 return []
def cutters(piece,bb):
 lo=piece['zmin']-.0001;hi=piece['zmax']+.0001
 if not piece['clip_xy']:return [G.BoundingBox(G.Point3d(bb.Min.X-1,bb.Min.Y-1,lo),G.Point3d(bb.Max.X+1,bb.Max.Y+1,hi)).ToBrep()]
 out=[]
 for poly in polygons(piece['allowed_local']):
  curves=[]
  for ring in poly:
   pts=[G.Point3d(a,b,lo) for a,b in ring];curves.append(G.PolylineCurve(pts))
  planar=G.Brep.CreatePlanarBreps(curves,.005)
  for b in planar or []:
   for face in b.Faces:
    ext=face.CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,hi-lo)),True)
    if ext and ext.IsValid and ext.IsSolid:
     if ext.SolidOrientation==G.BrepSolidOrientation.Inward:ext.Flip()
     out.append(ext)
 return out
count=0
for row in plans:
 if row['instance_index'] in done or row['instance_index'] in {x['instance_index'] for x in state['failures']}:continue
 if count>=BATCH:break
 count+=1;o=doc.Objects.FindId(System.Guid(row['original_id']));assert o
 if not row['needs_geometry_change']:
  state['done'].append(row['instance_index']);continue
 result=[];newobjects=[];errors=[]
 try:
  objects=o.InstanceDefinition.GetObjects();assert len(objects)==1;original=objects[0].Geometry.Duplicate();original.Transform(o.InstanceXform)
  for pi,piece in enumerate(row['pieces']):
   if piece['retained_footprint_fraction']<1e-6:result.append({'piece':pi,'floor':piece['floor'],'empty_trim':True});continue
   g=original.Duplicate();g.Transform(G.Transform.Translation(piece['shift_xy'][0],piece['shift_xy'][1],0));bb=g.GetBoundingBox(True);whole=abs(bb.Min.Z-piece['zmin'])<.01 and abs(bb.Max.Z-piece['zmax'])<.01
   if not piece['clip_xy'] and whole:parts=[g]
   else:
    if isinstance(g,G.Mesh):g=G.Brep.CreateFromMesh(g,True);g.MergeCoplanarFaces(.01,.001)
    assert isinstance(g,G.Brep);closed=g.IsSolid
    if closed and g.SolidOrientation==G.BrepSolidOrientation.Inward:g.Flip()
    cuts=cutters(piece,bb);assert cuts,'Empty cutter';parts=[]
    if closed:parts=list(G.Brep.CreateBooleanIntersection([g],cuts,.005) or [])
    else:
     fragments=[g]
     for cutter in cuts:
      split=g.Split(cutter,.005);candidate=list(split) if split else [g]
      for part in candidate:
       amp=G.AreaMassProperties.Compute(part);pt=amp.Centroid if amp else part.GetBoundingBox(True).Center
       if cutter.IsPointInside(pt,.01,False):parts.append(part)
    if not parts and piece['retained_footprint_fraction']>.01:raise Exception('Intersection returned empty')
    for part in parts:
     assert part.IsValid,'Invalid trim'
     if closed:assert part.IsSolid,'Unclosed trim'
   for part in parts:
    assert part.IsValid;at=o.Attributes.Duplicate();at.ObjectId=System.Guid.Empty;at.LayerIndex=layer(piece['floor'],row['zone']);at.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromLayer;at.ObjectColor=color
    for k,v in {'AIRun':run,'AIRole':'facade_slab_edge','AIFloor':piece['floor'],'PreviousFacadeId':row['original_id'],'SourceSUIndex':str(row['source_index']),'EdgeShiftXY_mm':str(piece['shift_xy']),'SlabSupportZ_mm':str(piece['slab_z'])}.items():at.SetUserString(k,v)
    newobjects.append((part,at));result.append({'piece':pi,'floor':piece['floor'],'shift_xy':piece['shift_xy'],'trim_xy':piece['clip_xy'],'type':str(part.ObjectType),'solid':part.IsSolid if isinstance(part,G.Brep) else part.IsClosed})
  created=[]
  for g,at in newobjects:
   sid=doc.Objects.Add(g,at);assert sid!=System.Guid.Empty;created.append(str(sid))
  assert doc.Objects.Delete(o.Id,True);state['removed_ids'].append(row['original_id']);state['created_ids'].extend(created);state['results'].append({'source_index':row['source_index'],'created':created,'pieces':result});state['done'].append(row['instance_index'])
 except Exception as e:state['failures'].append({'instance_index':row['instance_index'],'source_index':row['source_index'],'error':str(e)})
 if count%10==0:json.dump(state,open(statepath,'w'),indent=2)
json.dump(state,open(statepath,'w'),indent=2);result={'done':len(state['done']),'created':len(state['created_ids']),'removed':len(state['removed_ids']),'failures':state['failures'][-10:]};doc.Views.Redraw()
