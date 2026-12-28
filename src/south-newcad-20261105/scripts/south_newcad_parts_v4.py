import Rhino,System,json,importlib.util,math,os
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-newcad-20261105/';fr=json.load(open(r+'frames-texts.json'))['frames'];delta=json.load(open(r+'dorm-delta.json'));tol=.01;pending=[];warnings=[]
s=importlib.util.spec_from_file_location('shells','/.codex/skills/rhino-operation/scripts/wall_shells.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def keep(b,f,layer,role,solid=False,meta=None):
 if not b or not b.IsValid or (solid and (not b.IsSolid or len(b.DuplicateNakedEdgeCurves(True,True) or []))):raise Exception('Invalid '+f+' '+role)
 bb=b.GetBoundingBox(True)
 if bb.Min.X<-.1 or bb.Min.Y<-.1 or bb.Max.X>168200.1 or bb.Max.Y>118800.1:raise Exception('Outside frame')
 pending.append((b,f,layer,role,solid,meta or {}))
slabqa=[];firstouter=None
for f,j in [('1F',17),('2F',16),('3F',15),('4F',14),('5F',13),('6F',3)]:
 src=json.load(open(r+f+'-source.json'));z=src['z'];a=fr[j]['bbox'][0];cs=[]
 for item in src['items']:
  if item['role']!='slab' or not item['closed']:continue
  o=doc.Objects.FindId(System.Guid(item['source']));c=o.Geometry.DuplicateCurve();c.Transform(G.Transform.Translation(-a[0],-a[1],z));cs.append(c)
 fs=list(G.Brep.CreatePlanarBreps(cs,tol) or [])
 if not fs:raise Exception('No exact slab faces '+f)
 # Validate area against containment-parity source plan before accepting closed curves.
 plan=json.load(open(r+f+'-plan.json'))
 def ringarea(ps):return abs(sum(ps[k][0]*ps[(k+1)%len(ps)][1]-ps[(k+1)%len(ps)][0]*ps[k][1] for k in range(len(ps))))*.5
 expected=sum(ringarea(q['outer'])-sum(ringarea(hh) for hh in q['holes']) for q in plan['slabs']);actual=sum(G.AreaMassProperties.Compute(b).Area for b in fs)
 if abs(actual-expected)>max(10000,expected*1e-5):
  candidates=[];aa,bb=fr[j]['bbox']
  for o in doc.Objects:
   gg=o.Geometry
   if not isinstance(gg,G.Hatch):continue
   c=gg.GetBoundingBox(True).Center
   if not(aa[0]<=c.X<=bb[0] and aa[1]<=c.Y<=bb[1]):continue
   hcs=list(gg.Get3dCurves(True))+list(gg.Get3dCurves(False))
   for cc in hcs:cc.Transform(G.Transform.Translation(-a[0],-a[1],z))
   hbs=list(G.Brep.CreatePlanarBreps(hcs,tol) or [])
   if hbs and all(q.IsValid for q in hbs):
    ar=sum(G.AreaMassProperties.Compute(q).Area for q in hbs);candidates.append((abs(ar-expected),hbs,str(o.Id)))
  if candidates and min(x[0] for x in candidates)<=max(10000,expected*1e-5):
   err,fs,hid=min(candidates,key=lambda x:x[0]);warnings.append({'floor':f,'method':'Exact source Hatch loops recover inner openings','source_hatch':hid})
  else:
   fs=[]
   for po in plan['slabs']:
    pc=lambda ps:G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps]);fs.extend(G.Brep.CreatePlanarBreps([pc(po['outer'])]+[pc(hh) for hh in po['holes']],tol) or [])
   if not fs or abs(sum(G.AreaMassProperties.Compute(q).Area for q in fs)-expected)>max(10000,expected*1e-5):raise Exception('Cleaned source slab failed '+f)
   warnings.append({'floor':f,'method':'Node-cleaned source contour, maximum source sampling chord error 0.1mm; original closed-curve result filled openings','original_area_m2':actual/1e6,'clean_area_m2':sum(G.AreaMassProperties.Compute(q).Area for q in fs)/1e6,'retained_holes':[q.Loops.Count-1 for q in fs]})
 if f=='1F':firstouter=max(cs,key=lambda c:G.AreaMassProperties.Compute(c).Area).DuplicateCurve();firstouter.Transform(G.Transform.Translation(0,0,-z))
 slabqa.append({'floor':f,'area_m2':sum(G.AreaMassProperties.Compute(b).Area for b in fs)/1e6,'holes':[b.Loops.Count-1 for b in fs]})
 for face in fs:
  for role,base,height in [('slab_finish_200',0,-200),('slab_structure_100',-200,-100)]:
   ff=face.DuplicateBrep();ff.Transform(G.Transform.Translation(0,0,base));e=ff.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,height)),True);keep(e,f,'0-楼板线',role,True,{'ContourBasis':'20261105 UID156 exact closed source slab contours; open auxiliary lines excluded'})
# Ground remainder is recomputed because 1F plate perimeter changed.
frame=G.PolylineCurve([G.Point3d(0,0,0),G.Point3d(168200,0,0),G.Point3d(168200,118800,0),G.Point3d(0,118800,0),G.Point3d(0,0,0)])
for b in G.Brep.CreatePlanarBreps([frame,firstouter],tol):keep(b,'1F','场地-其他面域','site_infill',False,{'ContourBasis':'Frame minus latest 1F outer slab boundary; internal opening retained'})
for f,d in delta.items():
 p=json.load(open(r+f+'-plan.json'));z=p['z'];h=p['height']
 for i in d['component_indices']:
  if next(x['old_overlap_m2'] for x in d['wall_overlap'] if x['component']==i)>1e-6:raise Exception('New dorm wall overlaps existing')
  comp=p['components'][i];bodies=m.build_wall_shell_with_staged_fallback(comp)
  for b in bodies:b.Transform(G.Transform.Translation(0,0,z))
  if any(not b.IsValid or not b.IsSolid or len(b.DuplicateNakedEdgeCurves(True,True) or []) for b in bodies):
   bodies=[]
   for lev in comp['levels']:
    for poly in lev['polygons']:
     cv=lambda ps:G.PolylineCurve([G.Point3d(x,y,z+lev['z0']) for x,y in ps]);fs=G.Brep.CreatePlanarBreps([cv(poly['outer'])]+[cv(hh) for hh in poly['holes']],tol)
     if not fs:raise Exception('Staged dorm cap failed')
     for face in fs:
      b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,lev['z1']-lev['z0'])),True)
      if not b.IsValid or not b.IsSolid:raise Exception('Staged dorm extrusion failed')
      bodies.append(b)
   vol=sum(abs(G.VolumeMassProperties.Compute(b).Volume) for b in bodies)
   if abs(vol-comp['expected_volume'])>max(1,comp['expected_volume']*1e-6):raise Exception('Dorm staged volume mismatch')
   warnings.append({'floor':f,'component':i,'method':'absolute-Z closed stages after invalid shell trim','closed_parts':len(bodies)})
  for b in bodies:keep(b,f,'建-墙-砖','wall_solid',True,{'DormComponent':str(i)})
 for role,layer,rows,bh,z0 in [('window_plane','建-窗',d['windows'],h-1850,z+900),('door_plane','建-门',d['doors'],2200,z)]:
  for row in rows:
   if role=='window_plane':
    ps=row['outer'][:-1];es=[G.Line(G.Point3d(*ps[k],z0),G.Point3d(*ps[(k+1)%len(ps)],z0)) for k in range(len(ps))];k=min(range(len(es)),key=lambda k:es[k].Length);a=es[k].PointAt(.5);b=es[(k+len(es)//2)%len(es)].PointAt(.5)
   else:a=G.Point3d(row[0][0],row[0][1],z0);b=G.Point3d(row[-1][0],row[-1][1],z0)
   surf=G.Surface.CreateExtrusion(G.LineCurve(a,b),G.Vector3d(0,0,bh)).ToBrep();keep(surf,f,layer,role,False,{'BlockStart':json.dumps([a.X,a.Y,a.Z]),'BlockEnd':json.dumps([b.X,b.Y,b.Z]),'BlockHeight':str(bh)})
 for ps in d['railing']:
  c=G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps]);keep(G.Surface.CreateExtrusion(c,G.Vector3d(0,0,1200)).ToBrep(),f,'建-三维-栏杆','railing_plane')
parts=Rhino.FileIO.File3dm();parts.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;l=Rhino.DocObjects.Layer();l.Name='构件';parts.Layers.Add(l)
for b,f,layer,role,solid,meta in pending:
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.Name=role
 for k,v in dict(AIRun='south-newcad-20261105',AIRole=role,AIFloor=f,TargetSourceLayer=layer,SourceCADSHA256='05e54d5c8b5950241c3a3fb1039484b9c9e0c1de9cde58c7e91bb8ffef4831ea',**meta).items():a.SetUserString(k,str(v))
 parts.Objects.AddBrep(b,a)
path=r+'newcad-update-parts.3dm';assert not os.path.exists(path)
if not parts.Write(path,8):raise Exception('Parts save failed')
report={'objects':len(pending),'counts':dict(Counter(x[3] for x in pending)),'slab_qa':slabqa,'dorm_components':{f:len(d['component_indices']) for f,d in delta.items()},'source_doc':doc.RuntimeSerialNumber,'warnings':warnings};json.dump(report,open(r+'parts-report.json','w'),ensure_ascii=False,indent=2);result=report
