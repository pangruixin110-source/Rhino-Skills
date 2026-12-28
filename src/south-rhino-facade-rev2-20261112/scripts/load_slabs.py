import Rhino,System,json
G=Rhino.Geometry;r='.//artifacts/south-rhino-facade-rev2-20261112/';ok=doc.ReadFile('.//南方某小学/20261112-多层立面建模-第1次修改.3dm',Rhino.FileIO.FileReadOptions());assert ok
rows=[]
settings=Rhino.DocObjects.ObjectEnumeratorSettings();settings.HiddenObjects=True;settings.LockedObjects=True;settings.NormalObjects=True
for o in doc.Objects.GetObjectList(settings):
 if o.IsInstanceDefinitionGeometry or o.Attributes.GetUserString('AIRole')!='slab_finish_200':continue
 g=o.Geometry
 if isinstance(g,G.Extrusion):g=g.ToBrep()
 loops=[]
 for f in g.Faces:
  u,v=f.Domain(0).Mid,f.Domain(1).Mid;n=f.NormalAt(u,v)
  if abs(n.Z)<.999:continue
  c=f.PointAt(u,v)
  if abs(c.Z-g.GetBoundingBox(True).Max.Z)>.02:continue
  for loop in f.Loops:
   curve=loop.To3dCurve();yes,poly=curve.TryGetPolyline()
   if not yes:polycurve=curve.ToPolyline(.01,.01,0,200);yes,poly=polycurve.TryGetPolyline()
   assert yes;loops.append([[p.X,p.Y] for p in poly])
 rows.append({'id':str(o.Id),'zone':o.Attributes.GetUserString('BuildingZone') or 'Teaching','floor':o.Attributes.GetUserString('AIFloor'),'z':g.GetBoundingBox(True).Max.Z,'loops':loops})
json.dump(rows,open(r+'slab-footprints.json','w',encoding='utf-8'),ensure_ascii=False,indent=2);result={'slabs':len(rows),'loops':sum(len(x['loops']) for x in rows)}
