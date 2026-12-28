import Rhino,System,json
from collections import Counter,defaultdict
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';run='south-multifloor-20261105';settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
objs=[o for o in doc.Objects.GetObjectList(settings) if o.Attributes.GetUserString('AIRun')==run];bad=[];dims=[];outside=[];openids=[];by=defaultdict(list);tests={};fails=[];solidcount=0
for o in objs:
 g=o.Geometry;role=o.Attributes.GetUserString('AIRole');f=o.Attributes.GetUserString('AIFloor');by[f].append(o);p=json.load(open(r+f+'-plan.json'));z=p['z'];h=p['height'];bb=g.GetBoundingBox(True)
 if not g.IsValid:bad.append(str(o.Id))
 if role in ['wall_solid','column_solid','slab_finish_200','slab_structure_100']:
  solidcount+=1
  if not g.IsSolid or len(g.DuplicateNakedEdgeCurves(True,True) or []):openids.append(str(o.Id))
 if bb.Min.X<-.02 or bb.Min.Y<-.02 or bb.Max.X>168200.02 or bb.Max.Y>118800.02:outside.append(str(o.Id))
 want={'column_solid':(z,z+4800),'window_plane':(z+900,z+h-950),'door_plane':(z,z+2200),'railing_plane':(z,z+1200),'slab_finish_200':(z-200,z),'slab_structure_100':(z-300,z-200),'internal_road':(0,0),'external_road':(0,0),'site_infill':(0,0)}.get(role)
 if want and (abs(bb.Min.Z-want[0])>.02 or abs(bb.Max.Z-want[1])>.02):dims.append({'id':str(o.Id),'role':role,'floor':f,'actual':[bb.Min.Z,bb.Max.Z],'want':want})
 if role=='wall_solid' and (bb.Min.Z<z-.02 or bb.Max.Z>z+h-300+.02):dims.append({'id':str(o.Id),'role':role,'floor':f})
 if isinstance(o,Rhino.DocObjects.InstanceObject):
  for d in o.InstanceDefinition.GetObjects():
   if not isinstance(d.Geometry,(G.Brep,G.Surface,G.Extrusion)) or not d.Geometry.IsValid:bad.append('Block:'+str(o.Id))
for f,oo in by.items():
 p=json.load(open(r+f+'-plan.json'));walls=[o.Geometry for o in oo if o.Attributes.GetUserString('AIRole')=='wall_solid'];t=Counter();z=p['z'];h=p['height']
 for ps in p['doors']:
  mid=[(ps[0][k]+ps[-1][k])/2 for k in [0,1]]
  for key,zz,expect in [('door_clear',z+1100,False),('door_head',z+h-500,True)]:
   got=any(g.IsPointInside(G.Point3d(mid[0],mid[1],zz),.01,False) for g in walls)
   if got==expect:t[key]+=1
   else:fails.append({'floor':f,'key':key,'xy':mid})
 for poly in p['windows']:
  bb=G.BoundingBox([G.Point3d(a[0],a[1],0) for a in poly['outer']]);x=bb.Center.X;y=bb.Center.Y
  for key,zz,expect in [('window_clear',z+1500,False),('window_sill',z+450,True),('window_head',z+h-500,True)]:
   got=any(g.IsPointInside(G.Point3d(x,y,zz),.01,False) for g in walls)
   if got==expect:t[key]+=1
   else:fails.append({'floor':f,'key':key,'xy':[x,y]})
 tests[f]=dict(t)
sourcebad=[str(o.Id) for o in doc.Objects.GetObjectList(settings) if o.Attributes.GetUserString('AIRun')!=run and isinstance(o.Geometry,(G.Curve,G.Point)) and max(abs(o.Geometry.GetBoundingBox(True).Min.Z),abs(o.Geometry.GetBoundingBox(True).Max.Z))>.02]
report={'total':len(objs),'counts':dict(Counter(o.Attributes.GetUserString('AIRole') for o in objs)),'byfloor':{f:dict(Counter(o.Attributes.GetUserString('AIRole') for o in oo)) for f,oo in by.items()},'invalid':bad,'nonclosed_solids':openids,'solid_count':solidcount,'outside':outside,'dimension_failures':dims,'opening_tests':tests,'opening_failures':fails,'nonflat_source':sourcebad,'generated_ids':[str(o.Id) for o in objs]}
json.dump(report,open(r+'verification.json','w'),ensure_ascii=False,indent=2);result={k:v for k,v in report.items() if k not in ['generated_ids','byfloor','opening_tests']}
