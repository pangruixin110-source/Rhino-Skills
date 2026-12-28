import Rhino,System,json,os
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/';J=json.load(open(R+'inspection.json'));src=Rhino.FileIO.File3dm.Read(R+'base.3dm');cad=Rhino.FileIO.File3dm.Read(R+'cad-native.3dm');out=Rhino.FileIO.File3dm();out.Settings.ModelUnitSystem=Rhino.UnitSystem.Millimeters;lay=Rhino.DocObjects.Layer();lay.Name='extracted';out.Layers.Add(lay);records=[];sampled=[];tmp=[];fragments=[]
def pts(c):
 ok,pl=c.TryGetPolyline()
 if not ok:pl=c.ToPolyline(.1,.01,0,1000).ToPolyline()
 return [[p.X,p.Y]for p in pl]
def put(c,data):
 assert c.IsValid;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=0;a.ObjectId=System.Guid.NewGuid()
 for k,v in data.items():a.SetUserString(k,str(v))
 out.Objects.AddCurve(c,a);bb=c.GetBoundingBox(True);am=G.AreaMassProperties.Compute(c)if c.IsClosed else None;records.append(dict(data,id=str(a.ObjectId),bbox=[[bb.Min.X,bb.Min.Y,bb.Min.Z],[bb.Max.X,bb.Max.Y,bb.Max.Z]],area=am.Area if am else None,closed=c.IsClosed));sampled.append(dict(data,id=str(a.ObjectId),points=pts(c)))
def walk(o,xf,parent=''):
 g=o.Geometry;a=o.Attributes;layer=cad.Layers[a.LayerIndex].FullPath
 if isinstance(g,G.InstanceReferenceGeometry):
  idef=next(d for d in cad.AllInstanceDefinitions if d.Id==g.ParentIdefId);x=xf*g.Xform;lookup={o.Attributes.ObjectId:o for o in cad.Objects}
  for oid in idef.GetObjectIds():walk(lookup[oid],x,parent or str(a.ObjectId))
 elif isinstance(g,G.Curve)and layer=='0-楼板线':
  c=g.DuplicateCurve();c.Transform(xf);put(c,{'kind':'cad','source':str(a.ObjectId),'layer':layer,'block':parent})
 elif isinstance(g,G.Hatch):
  for inside in [False,True]:
   for k,c in enumerate(g.Get3dCurves(not inside)or[]):
    c.Transform(xf);put(c,{'kind':'cad-hatch','source':str(a.ObjectId),'layer':layer,'block':parent,'inner':inside})
for o in cad.Objects:
 if o.Attributes.Mode!=Rhino.DocObjects.ObjectMode.InstanceDefinitionObject:walk(o,G.Transform.Identity)
lookup={str(o.Attributes.ObjectId):o for o in src.Objects};doc.Objects.UnselectAll()
try:
 for row in J['slabs']:
  o=lookup[row['id']];b=o.Geometry.ToBrep()if isinstance(o.Geometry,G.Extrusion)else o.Geometry;face=max((f for f in b.Faces if f.IsPlanar(.01)and abs(f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid).Z)>.999),key=lambda f:f.GetBoundingBox(True).Center.Z)
  sid=doc.Objects.AddBrep(face.DuplicateFace(False));tmp.append(sid);doc.Objects.FindId(sid).Select(True)
  before={o.Id for o in doc.Objects};assert Rhino.RhinoApp.RunScript(doc.RuntimeSerialNumber,'_DupFaceBorder _Enter',False)
  added=[o for o in doc.Objects if o.Id not in before];tmp.extend(o.Id for o in added);assert all(isinstance(q.Geometry,G.Curve)for q in added)
  joined=G.Curve.JoinCurves([q.Geometry for q in added],.1)
  for c in joined:
   if not c.IsClosed and c.GetLength()>1 and c.PointAtStart.DistanceTo(c.PointAtEnd)<.1:
    fragments.append({'source':row['id'],'closed_gap':c.PointAtStart.DistanceTo(c.PointAtEnd)});assert c.MakeClosed(.1)
  extras=[c for c in joined if not c.IsClosed];assert all(c.GetLength()<.05 for c in extras),(row['id'],[c.GetLength()for c in extras])
  fragments.extend({'source':row['id'],'length':c.GetLength()}for c in extras);joined=[c for c in joined if c.IsClosed];assert len(joined)==face.Loops.Count,(row['id'],len(joined),face.Loops.Count)
  for k,q in enumerate(joined):
   c=q.DuplicateCurve();c.Transform(G.Transform.Translation(0,0,-c.GetBoundingBox(True).Center.Z));put(c,dict(kind='old-border',source=row['id'],floor=row['users']['AIFloor'],role=row['users']['AIRole'],drop=row['users'].get('LocalDrop','0'),loop=k))
  doc.Objects.UnselectAll()
  for qid in [sid]+[q.Id for q in added]:assert doc.Objects.Delete(qid,True);tmp.remove(qid)
finally:
 doc.Objects.UnselectAll()
 for qid in tmp:doc.Objects.Delete(qid,True)
assert out.Write(R+'boundary-curves.3dm',8);json.dump(records,open(R+'boundary-records.json','w'),ensure_ascii=False,indent=2);json.dump(sampled,open(R+'boundary-samples.json','w'),ensure_ascii=False,indent=2);json.dump(fragments,open(R+'dupfaceborder-fragments.json','w'),indent=2);result={'dupfaceborder_faces':len(J['slabs']),'extracted_curves':len(records),'cad_curves':sum(r['kind'].startswith('cad')for r in records),'temporary_objects_removed':not tmp}
