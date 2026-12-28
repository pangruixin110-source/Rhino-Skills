import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-multifloor-20261105/';run='south-multifloor-20261105';frames=json.load(open(r+'frames-texts.json'))['frames'];pending=[];report=[]
for f,j in [('1F',17),('2F',16)]:
 d=json.load(open(r+f+'-source.json'));z=d['z'];a=frames[j]['bbox'][0]
 if f=='1F':
  hatch=doc.Objects.FindId(System.Guid('9be4c3fb-0f80-4dab-b2e0-a90dc804960f')).Geometry;cs=list(hatch.Get3dCurves(True))+list(hatch.Get3dCurves(False));basis='Exact source slab hatch boundary, matching 0-楼板线 contour and five openings'
 else:cs=[doc.Objects.FindId(System.Guid(i['source'])).Geometry.DuplicateCurve() for i in d['items'] if i['role']=='slab' and i['closed']];basis='Exact closed source 0-楼板线 contours, two openings; open auxiliary lines excluded'
 for c in cs:c.Transform(G.Transform.Translation(-a[0],-a[1],z))
 fs=G.Brep.CreatePlanarBreps(cs,.01)
 if not fs:raise Exception('No faces')
 old=[o for o in doc.Objects if o.Attributes.GetUserString('AIRun')==run and o.Attributes.GetUserString('AIFloor')==f and o.Attributes.GetUserString('AIRole') in ['slab_finish_200','slab_structure_100']]
 for role,base,h in [('slab_finish_200',0,-200),('slab_structure_100',-200,-100)]:
  at=next(o.Attributes.Duplicate() for o in old if o.Attributes.GetUserString('AIRole')==role);at.SetUserString('ContourBasis',basis)
  for face in fs:
   ff=face.DuplicateBrep();ff.Transform(G.Transform.Translation(0,0,base));b=ff.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,h)),True)
   if not b.IsValid or not b.IsSolid:raise Exception('Invalid exact slab')
   pending.append((b,at))
 for o in old:
  if not doc.Objects.Delete(o.Id,True):raise Exception('Replace failed')
 report.append({'floor':f,'area':sum(G.AreaMassProperties.Compute(x).Area for x in fs),'holes':[x.Loops.Count-1 for x in fs],'basis':basis})
for b,a in pending:doc.Objects.AddBrep(b,a)
# Exact ground remainder outside first-floor outer slab. Interior slab holes stay void.
hatch=doc.Objects.FindId(System.Guid('9be4c3fb-0f80-4dab-b2e0-a90dc804960f')).Geometry;a=frames[17]['bbox'][0];outers=list(hatch.Get3dCurves(True))
for c in outers:c.Transform(G.Transform.Translation(-a[0],-a[1],0))
frame=G.PolylineCurve([G.Point3d(0,0,0),G.Point3d(168200,0,0),G.Point3d(168200,118800,0),G.Point3d(0,118800,0),G.Point3d(0,0,0)])
bs=G.Brep.CreatePlanarBreps([frame]+outers,.01);parent=next(l for l in doc.Layers if l.FullPath=='AI建模::1F');l=Rhino.DocObjects.Layer();l.Name='场地-其他面域';l.ParentLayerId=parent.Id;l.Color=System.Drawing.Color.FromArgb(160,180,145);idx=doc.Layers.Add(l)
if idx<0:raise Exception('Site layer failed')
for b in bs:
 if not b.IsValid:raise Exception('Site invalid')
 at=Rhino.DocObjects.ObjectAttributes();at.LayerIndex=idx
 for k,v in {'AIRun':run,'AIFloor':'1F','AIRole':'site_infill','ContourBasis':'Frame minus exact first-floor slab outer boundary; slab openings not infilled'}.items():at.SetUserString(k,v)
 doc.Objects.AddBrep(b,at)
result={'slabs':report,'site_surfaces':len(bs),'site_area':sum(G.AreaMassProperties.Compute(b).Area for b in bs)};json.dump(result,open(r+'exact-slabs-site.json','w'),ensure_ascii=False,indent=2)
