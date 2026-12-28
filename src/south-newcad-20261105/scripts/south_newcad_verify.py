import Rhino,System,json
from collections import Counter,defaultdict
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';baseline=json.load(open(r+'merge-baseline.json'));merge=json.load(open(r+'merge-report.json'));removed=set(merge['removed_ids']);missing=[];changed=[]
for row in baseline:
 if row['id'] in removed or row['id'] in merge.get('modified_display_ids',[]):continue
 o=doc.Objects.FindId(System.Guid(row['id']))
 if o is None:missing.append(row['id'])
 elif o.Geometry.DataCRC(0)!=row['crc'] or o.Attributes.LayerIndex!=row['layer']:changed.append(row['id'])
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
allmodel=[o for o in doc.Objects.GetObjectList(settings) if o.Attributes.GetUserString('AIRun')];new=[o for o in allmodel if o.Attributes.GetUserString('AIRun')=='south-newcad-20261105'];invalid=[];unclosed=[];outside=[];dims=[];by=defaultdict(list)
for o in allmodel:
 g=o.Geometry;role=o.Attributes.GetUserString('AIRole');f=o.Attributes.GetUserString('AIFloor');by[f].append(o)
 if not g.IsValid:invalid.append(str(o.Id))
 if role in ['wall_solid','column_solid','slab_finish_200','slab_structure_100'] and (not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or [])):unclosed.append(str(o.Id))
 if o in new:
  p=json.load(open(r+f+'-plan.json'));z=p['z'];h=p['height'];bb=g.GetBoundingBox(True)
  if bb.Min.X<-.1 or bb.Min.Y<-.1 or bb.Max.X>168200.1 or bb.Max.Y>118800.1:outside.append(str(o.Id))
  want={'door_plane':(z,z+2200),'window_plane':(z+900,z+h-950),'railing_plane':(z,z+1200),'slab_finish_200':(z-200,z),'slab_structure_100':(z-300,z-200),'site_infill':(0,0)}.get(role)
  if want and (abs(bb.Min.Z-want[0])>.02 or abs(bb.Max.Z-want[1])>.02):dims.append(str(o.Id))
  if role=='wall_solid' and (bb.Min.Z<z-.02 or bb.Max.Z>z+h-300+.02):dims.append(str(o.Id))
opening=[];fails=[];delta=json.load(open(r+'dorm-delta.json'))
for f,d in delta.items():
 p=json.load(open(r+f+'-plan.json'));z=p['z'];h=p['height'];walls=[o.Geometry for o in by[f] if o.Attributes.GetUserString('AIRole')=='wall_solid'];cc=Counter()
 for ps in d['doors']:
  x=(ps[0][0]+ps[-1][0])/2;y=(ps[0][1]+ps[-1][1])/2
  for key,zz,expect in [('door_clear',z+1100,False),('door_head',z+h-500,True)]:
   got=any(g.IsPointInside(G.Point3d(x,y,zz),.01,False) for g in walls)
   if got==expect:cc[key]+=1
   else:fails.append({'floor':f,'key':key,'xy':[x,y]})
 for po in d['windows']:
  b=G.BoundingBox([G.Point3d(x,y,0) for x,y in po['outer']]);x=b.Center.X;y=b.Center.Y
  for key,zz,expect in [('window_clear',z+1500,False),('window_sill',z+450,True),('window_head',z+h-500,True)]:
   got=any(g.IsPointInside(G.Point3d(x,y,zz),.01,False) for g in walls)
   if got==expect:cc[key]+=1
   else:fails.append({'floor':f,'key':key,'xy':[x,y]})
 opening.append({'floor':f,'passed':dict(cc)})
# Slab net area and thickness, plus retained opening sample points.
qa=[];holefail=[];volfail=[];areas={q['floor']:q['area_m2'] for q in json.load(open(r+'parts-report.json'))['slab_qa']}
for f,points in json.load(open(r+'slab-hole-samples.json')).items():
 z=json.load(open(r+f+'-plan.json'))['z'];slabs=[o.Geometry for o in by[f] if o.Attributes.GetUserString('AIRole')=='slab_finish_200']
 for x,y in points:
  if any(g.IsPointInside(G.Point3d(x,y,z-100),.01,False) for g in slabs):holefail.append({'floor':f,'xy':[x,y]})
 for role,t in [('slab_finish_200',.2),('slab_structure_100',.1)]:
  vol=sum(abs(G.VolumeMassProperties.Compute(o.Geometry).Volume)/1e9 for o in by[f] if o.Attributes.GetUserString('AIRole')==role);want=areas[f]*t
  if abs(vol-want)>max(.001,want*1e-6):volfail.append({'floor':f,'role':role,'actual':vol,'expected':want})
  qa.append({'floor':f,'role':role,'volume_m3':vol,'expected':want})
report={'model_objects':len(allmodel),'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in allmodel)),'original_kept':len(baseline)-len(removed)-len(merge.get('modified_display_ids',[])),'removed_superseded':len(removed),'original_missing_unexpected':missing,'original_changed_unexpected':changed,'new_objects':len(new),'invalid':invalid,'nonclosed_solids':unclosed,'outside':outside,'dimension_failures':dims,'opening_tests':opening,'opening_failures':fails,'filled_hole_failures':holefail,'slab_volume_failures':volfail,'slab_qa':qa,'model_ids':[str(o.Id) for o in allmodel]};json.dump(report,open(r+'verification.json','w'),indent=2);json.dump(report['model_ids'],open(r+'generated-ids.json','w'));result={k:v for k,v in report.items() if k not in ['model_ids','slab_qa']}
if missing or changed or invalid or unclosed or outside or dims or fails or holefail or volfail or len(allmodel)!=(1742-21+merge['added']):raise Exception('Merged model validation failed')
