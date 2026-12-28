import Rhino,System,json
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';p=json.load(open(r+'update-plan.json'))['floors'];m=json.load(open(r+'merge-report.json'));removed=set(m['removed_ids']);bad=[]
for row in json.load(open(r+'baseline.json')):
 if row['id'] in removed:continue
 o=doc.Objects.FindId(System.Guid(row['id']))
 if not o or o.Geometry.DataCRC(0)!=row['crc'] or doc.Layers[o.Attributes.LayerIndex].FullPath!=row['layer']:bad.append({'preservation':row['id']})
s=Rhino.DocObjects.ObjectEnumeratorSettings();s.HiddenObjects=True;s.NormalObjects=True;s.LockedObjects=True;objs=[o for o in doc.Objects.GetObjectList(s) if doc.Layers[o.Attributes.LayerIndex].FullPath.startswith('AI建模::')];columns=[];solid=0
for o in objs:
 g=o.Geometry;a=o.Attributes;role=a.GetUserString('AIRole');f=a.GetUserString('AIFloor');bb=g.GetBoundingBox(True)
 if not g.IsValid:bad.append({'invalid':str(o.Id)})
 if role in ['column_solid','wall_solid','slab_finish_200','slab_structure_100','sliding_door_leaf']:
  if not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or []):bad.append({'nonclosed':str(o.Id)})
  else:solid+=1
 if role=='column_solid':
  want=float(a.GetUserString('FloorHeight'));actual=bb.Max.Z-bb.Min.Z
  if abs(actual-want)>.01:bad.append({'column_height':str(o.Id),'want':want,'got':actual})
  columns.append({'floor':f,'zone':a.GetUserString('BuildingZone'),'height':actual,'bottom':bb.Min.Z,'top':bb.Max.Z})
 if a.GetUserString('BuildingZone')=='Dormitory':
  z=p[f]['z'];want={'column_solid':(z,z+3600),'door_plane':(z,z+2200),'window_plane':(z+900,z+2650),'railing_plane':(z,z+1200),'sliding_door_leaf':(z,z+2200),'slab_finish_200':(z-200,z),'slab_structure_100':(z-300,z-200)}.get(role)
  if want and (abs(bb.Min.Z-want[0])>.05 or abs(bb.Max.Z-want[1])>.05):bad.append({'dorm_height':str(o.Id),'role':role,'want':want,'bbox':[bb.Min.Z,bb.Max.Z]})
# sliding door centres must be clear through wall below 2200 and solid above lintel
checks=[]
for f,d in p.items():
 walls=[o.Geometry for o in objs if o.Attributes.GetUserString('AIRole')=='wall_solid' and o.Attributes.GetUserString('AIFloor')==f]
 for door in d['sliding']:
  aa,bb=door['baseline'];x=(aa[0]+bb[0])/2;y=(aa[1]+bb[1])/2
  # CAD sliding track may sit close to wall face: test intersected original wall centreline across its thickness.
  clear=not any(g.IsPointInside(G.Point3d(x,y,d['z']+1100),.01,False) for g in walls)
  head=any(g.IsPointInside(G.Point3d(x,y+dy,d['z']+3000),.01,False) for g in walls for dy in [-150,-100,-50,0,50,100,150])
  checks.append({'floor':f,'source':door['source'],'clear':clear,'head':head})
  if not clear or not head:bad.append({'sliding_opening':checks[-1]})
# slab planar components are united before extrusion; each dorm floor has one contiguous face with original holes
slabs=[]
for f,d in p.items():
 for role,t in [('slab_finish_200',200),('slab_structure_100',100)]:
  for zone,key in [('Dormitory','slab_dorm'),('Teaching','slab_rest')]:
   def area(poly):
    def ring(q):return abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)))/2)
    return ring(poly['outer'])-sum(ring(h) for h in poly['holes'])
   expected=sum(area(q) for q in d[key])*t
   gs=[o.Geometry for o in objs if o.Attributes.GetUserString('AIFloor')==f and o.Attributes.GetUserString('AIRole')==role and o.Attributes.GetUserString('BuildingZone')==zone]
   actual=sum(abs(G.VolumeMassProperties.Compute(g).Volume) for g in gs)
   if abs(actual-expected)>max(1,expected*1e-6):bad.append({'slab_volume':f,'zone':zone})
   slabs.append({'floor':f,'zone':zone,'role':role,'pieces':len(gs),'volume_m3':actual/1e9})
coverage=[]
for row in json.load(open(r+'wall-interior-samples.json')):
 walls=[o.Geometry for o in objs if o.Attributes.GetUserString('AIRole')=='wall_solid' and o.Attributes.GetUserString('AIFloor')==row['f']]
 ok=any(g.IsPointInside(G.Point3d(*row['p']),.01,False) for g in walls)
 if not ok:bad.append({'missing_wall_interior':row})
 coverage.append(ok)
report={'wall_coverage_tests':len(coverage),'model_objects':len(objs),'closed_valid_solids':solid,'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in objs)),'unchanged_preserved':2026-len(removed),'columns':columns,'sliding_opening_checks':checks,'slab_checks':slabs,'failures':bad};json.dump(report,open(r+'verification.json','w'),indent=2);json.dump([str(o.Id) for o in objs],open(r+'generated-ids.json','w'));result={k:v for k,v in report.items() if k not in ['columns','sliding_opening_checks','slab_checks']}
if bad:raise Exception('Verification failures '+str(len(bad)))
