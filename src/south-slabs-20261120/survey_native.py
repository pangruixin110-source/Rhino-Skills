import Rhino,System,json,collections
G=Rhino.Geometry;R='.//artifacts/south-slabs-20261120/'
d=Rhino.RhinoDoc.CreateHeadless(None);assert d.Import(R+'楼板线.dwg');opt=Rhino.FileIO.FileWriteOptions();opt.FileVersion=8;opt.SuppressDialogBoxes=True;assert d.WriteFile(R+'cad-native.3dm',opt)
def pt(p):return [p.X,p.Y,p.Z]
def box(g):
 b=g.GetBoundingBox(True);return [pt(b.Min),pt(b.Max)]
rows=[]
for o in d.Objects:
 g=o.Geometry;a=o.Attributes;r={'id':str(o.Id),'layer':d.Layers[a.LayerIndex].FullPath,'type':str(g.GetType().Name),'bbox':box(g),'name':a.Name}
 if isinstance(g,G.TextEntity):r['text']=g.PlainText
 if isinstance(g,G.Curve):
  r.update(closed=g.IsClosed,length=g.GetLength(),start=pt(g.PointAtStart),end=pt(g.PointAtEnd));am=G.AreaMassProperties.Compute(g)if g.IsClosed else None
  if am:r['area']=am.Area
 if isinstance(g,G.InstanceReferenceGeometry):r['definition']=str(g.ParentIdefId)
 rows.append(r)
slabs=[];roles=collections.Counter()
s=Rhino.DocObjects.ObjectEnumeratorSettings();s.NormalObjects=True;s.HiddenObjects=True;s.LockedObjects=True
for o in doc.Objects.GetObjectList(s):
 a=o.Attributes;role=a.GetUserString('AIRole');roles[role]+=1
 if role and ('slab'in role or 'drop'in role):
  g=o.Geometry;u=a.GetUserStrings();row={'id':str(o.Id),'layer':doc.Layers[a.LayerIndex].FullPath,'type':str(g.GetType().Name),'bbox':box(g),'name':a.Name,'users':{k:u[k]for k in u.AllKeys}}
  b=g.ToBrep()if isinstance(g,G.Extrusion)else g
  if isinstance(b,G.Brep):row['horizontal_faces']=[{'index':f.FaceIndex,'bbox':box(f),'loops':f.Loops.Count,'area':G.AreaMassProperties.Compute(f).Area}for f in b.Faces if f.IsPlanar(.01)and abs(f.NormalAt(f.Domain(0).Mid,f.Domain(1).Mid).Z)>.999]
  slabs.append(row)
result={'docserial':doc.RuntimeSerialNumber,'cadserial':d.RuntimeSerialNumber,'cad_objects':rows,'roles':dict(roles),'slabs':slabs,'layers':[l.FullPath for l in doc.Layers if not l.IsDeleted]};json.dump(result,open(R+'inspection.json','w'),ensure_ascii=False,indent=2);result={'cad_objects':len(rows),'cad_layers':list(set(r['layer']for r in rows)),'slabs':len(slabs),'roles':dict(roles)}
