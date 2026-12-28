import Rhino,System,json
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-repair-20261105/';baseline=json.load(open(r+'baseline.json'));bids={x['id'] for x in baseline};mismatch=[];missing=[]
for row in baseline:
 o=doc.Objects.FindId(System.Guid(row['id']))
 if o is None:missing.append(row['id']);continue
 if o.Geometry.DataCRC(0)!=row['crc'] or o.Attributes.LayerIndex!=row['layer']:mismatch.append(row['id'])
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
objs=[o for o in doc.Objects.GetObjectList(settings) if o.Attributes.GetUserString('AIRun')=='south-repair-20261105'];bad=[];openids=[];dims=[];outside=[];volume=[]
for o in objs:
 g=o.Geometry;bb=g.GetBoundingBox(True);role=o.Attributes.GetUserString('AIRole');f=o.Attributes.GetUserString('AIFloor');z=4800 if f=='2F' else 15800
 if not g.IsValid:bad.append(str(o.Id))
 if bb.Min.X<-.1 or bb.Min.Y<-.1 or bb.Max.X>168200.1 or bb.Max.Y>118800.1:outside.append(str(o.Id))
 if role in ['slab_finish_200','slab_structure_100']:
  if not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or []):openids.append(str(o.Id))
  lo,hi=(z-200,z) if role=='slab_finish_200' else (z-300,z-200)
  if abs(bb.Min.Z-lo)>.01 or abs(bb.Max.Z-hi)>.01:dims.append(str(o.Id))
  volume.append({'id':str(o.Id),'floor':f,'role':role,'volume_m3':abs(G.VolumeMassProperties.Compute(g).Volume)/1e9})
# Check solid coverage at representative platform/terrace and retained courtyard points.
allslabs=[o.Geometry for o in doc.Objects.GetObjectList(settings) if o.Attributes.GetUserString('AIFloor') in ['2F','5F'] and o.Attributes.GetUserString('AIRole')=='slab_finish_200'];tests=[]
for f,x,y,expect in [('2F',110000,60000,True),('2F',120000,90000,True),('2F',56000,85000,True),('2F',40000,85000,False),('2F',62000,85000,False),('2F',86000,85000,False),('5F',70000,40000,True),('5F',50000,48000,True),('5F',73000,52000,True),('5F',72000,85000,True),('5F',50000,85000,False),('5F',50000,56000,False)]:
 z=4800 if f=='2F' else 15800;got=any(g.IsPointInside(G.Point3d(x,y,z-100),.01,False) for g in allslabs);tests.append({'floor':f,'xy':[x,y],'expected':expect,'actual':got,'passed':got==expect})
report={'baseline_objects':len(baseline),'baseline_missing':missing,'baseline_geometry_or_layer_changed':mismatch,'added_objects':len(objs),'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in objs)),'invalid':bad,'nonclosed':openids,'wrong_height':dims,'outside_frame':outside,'coverage_tests':tests,'volume':volume,'new_ids':[str(o.Id) for o in objs]};json.dump(report,open(r+'verification.json','w'),indent=2);result={k:v for k,v in report.items() if k not in ['new_ids','volume']}
if missing or mismatch or bad or openids or dims or outside or any(not t['passed'] for t in tests):raise Exception('Repair validation failed: see verification.json')
