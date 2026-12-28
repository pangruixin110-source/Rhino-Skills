import Rhino,System,json
from collections import Counter
G=Rhino.Geometry;r='.//artifacts/south-repair-20261105/';p=json.load(open(r+'repair-plan.json'));run='south-repair-20261105';tol=.01;pending=[]
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
assert not any(o.Attributes.GetUserString('AIRun')==run for o in doc.Objects.GetObjectList(settings))
def cv(ps,z):return G.PolylineCurve([G.Point3d(x,y,z) for x,y in ps])
def faces(poly,z):
 fs=G.Brep.CreatePlanarBreps([cv(poly['outer'],z)]+[cv(x,z) for x in poly['holes']],tol)
 if not fs:raise Exception('Planar failed')
 return fs
for f in ['2F','5F']:
 z=p[f]['base'];li=next(l.Index for l in doc.Layers if l.FullPath=='AI建模::'+f+'::0-楼板线')
 for poly in p[f]['patches']:
  for role,z0,thick in [('slab_finish_200',z,-200),('slab_structure_100',z-200,-100)]:
   for face in faces(poly,z0):
    b=face.Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,0,thick)),True)
    if not b or not b.IsValid or not b.IsSolid or len(b.DuplicateNakedEdgeCurves(True,True) or []):raise Exception('Invalid patch '+f)
    pending.append((b,li,role,f,None))
# Paint surfaces follow actual CAD sports contours; all source layer attributes stay unchanged.
parent=next(l for l in doc.Layers if l.FullPath=='AI建模::2F');name='Z-SITE-SPRT(体育活动场地)';source=doc.Layers.FindName(name)
li=next((l.Index for l in doc.Layers if l.ParentLayerId==parent.Id and l.Name==name),None)
if li is None:
 l=Rhino.DocObjects.Layer();l.Name=name;l.ParentLayerId=parent.Id
 if source:l.Color=source.Color
 li=doc.Layers.Add(l)
 if li<0:raise Exception('Sports layer failed')
sports=p['sports'];outer=sports['outer'];inner=sports['inner'];ring={'outer':outer['outer'],'holes':[inner['outer']]}
for poly,role,color in [(ring,'running_track_finish',(165,67,50)),(inner,'sports_field_finish',(70,130,85))]:
 for b in faces(poly,4800.5):pending.append((b,li,role,'2F',color))
# White lane separators from exact same source line samples, 50mm paint width.
paint=json.load(open(r+'sports-lane-paint.json'))
for poly in paint:
 for b in faces(poly,4801):pending.append((b,li,'sports_lane_paint','2F',(245,245,240)))
ids=[]
for b,li,role,f,color in pending:
 if not b.IsValid:raise Exception('Invalid new surface')
 a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=li;a.Name=role
 for k,v in {'AIRun':run,'AIRole':role,'AIFloor':f,'AIRevision':'2','RepairBasis':p[f]['basis'] if f in p else 'Source sports CAD contours'}.items():a.SetUserString(k,v)
 if color:a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromObject;a.ObjectColor=System.Drawing.Color.FromArgb(*color)
 oid=doc.Objects.AddBrep(b,a)
 if oid==System.Guid.Empty:raise Exception('Add failed')
 ids.append(str(oid))
report={'created_ids':ids,'counts':dict(Counter(x[2] for x in pending)),'added_objects':len(ids),'original_objects_deleted':0};json.dump(report,open(r+'build-report.json','w'),indent=2);result={k:v for k,v in report.items() if k!='created_ids'};doc.Views.Redraw()
