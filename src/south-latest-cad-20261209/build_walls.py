import Rhino,System,json,math,os,hashlib,importlib.util
G=Rhino.Geometry
R='.//artifacts/south-latest-cad-20261209/'
P=json.load(open(R+'solid-plan.json'));TOL=.000001
s=importlib.util.spec_from_file_location('solid','/.codex/skills/rhino-planar-solids/scripts/planar_solids.py');solid=importlib.util.module_from_spec(s);s.loader.exec_module(solid)
os.makedirs(R+'native-wall-cache',exist_ok=True);report=[];failed=[];out=Rhino.FileIO.File3dm();lay=Rhino.DocObjects.Layer();lay.Name='AI预处理新墙';out.Layers.Add(lay)
def ringcurve(ps,z,arcs):
 pts=[list(p)for p in ps[:-1]];n=len(pts);labels=[]
 for i,a in enumerate(pts):
  b=pts[(i+1)%n];lab=None
  for j,c in enumerate(arcs):
   cen=c['center'];rad=c['radius'];ra=math.dist(a,cen);rb=math.dist(b,cen)
   if max(abs(ra-rad),abs(rb-rad))<.0015 and math.dist(a,b)<rad*.25 and math.dist(a,b)>.01:lab=j;break
  labels.append(lab)
 # Only reconstruct supported consecutive arc samples; retain isolated true straight chords.
 labels=[lab if lab is not None and(lab==labels[(i-1)%n]or lab==labels[(i+1)%n])else None for i,lab in enumerate(labels)]
 start=next((i for i in range(n)if labels[i]!=labels[(i-1)%n]or labels[i]is None),0);pts=pts[start:]+pts[:start];labels=labels[start:]+labels[:start];pts.append(pts[0]);segments=[];i=0
 def point(a):return G.Point3d(a[0],a[1],z)
 # Snap just the endpoints of analytic arc runs consistently with adjacent line segments.
 for k in range(n):
  labs=[labels[k],labels[(k-1)%n]];lab=next((l for l in labs if l is not None),None)
  if lab is not None:
   c=arcs[lab];v=[pts[k][0]-c['center'][0],pts[k][1]-c['center'][1]];ll=math.hypot(*v);pts[k]=[c['center'][0]+v[0]*c['radius']/ll,c['center'][1]+v[1]*c['radius']/ll]
 pts[-1]=pts[0]
 while i<n:
  lab=labels[i];end=i+1
  if lab is not None:
   while end<n and labels[end]==lab:end+=1
   c=arcs[lab];a=pts[i];b=pts[end];cen=c['center'];aa=math.atan2(a[1]-cen[1],a[0]-cen[0]);bb=math.atan2(b[1]-cen[1],b[0]-cen[0]);delta=(bb-aa+math.pi)%(2*math.pi)-math.pi;mid=aa+delta/2;mp=[cen[0]+c['radius']*math.cos(mid),cen[1]+c['radius']*math.sin(mid)];arc=G.Arc(point(a),point(mp),point(b));assert arc.IsValid;segments.append(G.ArcCurve(arc))
  else:
   if math.dist(pts[i],pts[end])>1e-7:segments.append(G.LineCurve(point(pts[i]),point(pts[end])))
  i=end
 curve=G.PolyCurve()
 for c in segments:assert curve.Append(c)
 assert curve.IsClosed and curve.IsValid;return curve

def caps(poly,z,arcs):
 # Explicit inner loops prevent the automatic nesting sorter from silently returning a room-filling island.
 cs=[ringcurve(q,z,arcs)for q in[poly['outer']]+poly['holes']];bs=G.Brep.CreatePlanarBreps(cs[0],TOL);assert bs and len(bs)==1 and bs[0].Faces.Count==1;brep=bs[0]
 for c in cs[1:]:assert brep.Loops.AddPlanarFaceLoop(0,G.BrepLoopType.Inner,[c])is not None
 brep.Compact();assert brep.IsValid,brep.IsValidWithLog()
 expected=G.AreaMassProperties.Compute(cs[0]).Area-sum(G.AreaMassProperties.Compute(c).Area for c in cs[1:]);area=G.AreaMassProperties.Compute(brep).Area
 assert abs(area-expected)<max(.0001,expected*1e-8),('cap area',area,expected)
 return[brep]
def build(row):
 component=row['component'];arcs=row['arcs'];faces=[];expected=0.;arcsegments=0
 for lv in component['levels']:
  for p in lv['polygons']:
   area=G.AreaMassProperties.Compute(ringcurve(p['outer'],0,arcs)).Area-sum(G.AreaMassProperties.Compute(ringcurve(h,0,arcs)).Area for h in p['holes']);expected+=area*(lv['z1']-lv['z0'])
   for ps in [p['outer']]+p['holes']:
    cv=ringcurve(ps,lv['z0'],arcs)
    for seg in cv.DuplicateSegments():
     arcsegments+=isinstance(seg,G.ArcCurve);faces.append(G.Surface.CreateExtrusion(seg,G.Vector3d(0,0,lv['z1']-lv['z0'])).ToBrep())
 for cap in component['caps']:
  for p in cap['polygons']:faces.extend(caps(p,cap['z'],arcs))
 expected_surface_area=sum(G.AreaMassProperties.Compute(face).Area for face in faces);bs=G.Brep.JoinBreps(faces,TOL);assert bs,'Join failed';qs=[]
 for b in bs:
  b.MergeCoplanarFaces(TOL)
  if b.SolidOrientation==G.BrepSolidOrientation.Inward:b.Flip()
  qs.append(solid.audit_solid(b,TOL,require_planar=False,require_merged=True))
 actual_surface_area=sum(G.AreaMassProperties.Compute(b).Area for b in bs);assert abs(actual_surface_area-expected_surface_area)<max(.001,expected_surface_area*1e-6),('surface area drift',actual_surface_area,expected_surface_area)
 actual=sum(q['volume']for q in qs);assert abs(actual-expected)<max(.001,expected*1e-6),('volume',actual,expected)
 for b in bs:assert b.Transform(G.Transform.Translation(*row['origin']))
 return list(bs),{'expected_analytic_volume':expected,'actual_volume':actual,'analytic_arc_segments':arcsegments,'expected_surface_area':expected_surface_area,'actual_surface_area':actual_surface_area,'explicit_inner_loops':True,'solids':qs}
diff=json.load(open(R+'component-diff.json'))
for fl,plan in P.items():
 for row in plan['components']:
  if row['index'] not in diff[fl]['new_build']:continue
  key=fl+'-'+str(row['index']);sig=hashlib.sha256(json.dumps({'row':row,'cap_method':'explicit-inner-v2'},sort_keys=True).encode()).hexdigest();cp=R+'native-wall-cache/'+key+'.3dm';jp=R+'native-wall-cache/'+key+'.json';json.dump({'floor':fl,'index':row['index'],'done':len(report),'failed':failed},open(R+'native-wall-progress.json','w'))
  try:
   if os.path.exists(cp)and os.path.exists(jp)and json.load(open(jp))['signature']==sig:
    cf=Rhino.FileIO.File3dm.Read(cp);bs=[o.Geometry.DuplicateBrep()for o in cf.Objects];qa=json.load(open(jp))['qa']
   else:
    bs,qa=build(row);cf=Rhino.FileIO.File3dm()
    for b in bs:cf.Objects.AddBrep(b)
    assert cf.Write(cp,8);json.dump({'signature':sig,'qa':qa},open(jp,'w'))
   ids=[]
   for b in bs:
    a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.ObjectId=System.Guid.NewGuid();a.WireDensity=-1;a.Name=fl+'-新墙-'+str(row['index'])
    for k,v in {'AIRun':'south-latest-cad-20261209','AIRole':'wall_solid','AIFloor':fl,'BuildingZone':'Teaching','WallComponent':row['index'],'FloorBase':plan['z'],'FloorHeight':plan['height'],'WallTop':plan['wall_top'],'WindowBottom':plan['window_sill'],'WindowTop':plan['window_head'],'SourceCADMailUID':191,'WallMethod':'direct CAD layer geometry; differential caps; exact arcs'}.items():a.SetUserString(k,str(v))
    out.Objects.AddBrep(b,a);ids.append(str(a.ObjectId))
   report.append({'floor':fl,'index':row['index'],'ids':ids,'qa':qa})
  except Exception as e:failed.append({'floor':fl,'index':row['index'],'error':str(e)})
json.dump({'walls':report,'failures':failed},open(R+'native-wall-report.json','w'),ensure_ascii=False,indent=2)
assert out.Write(R+'wall-parts.3dm',8)
result={'components':len(report),'pieces':sum(len(r['ids'])for r in report),'failures':failed}
