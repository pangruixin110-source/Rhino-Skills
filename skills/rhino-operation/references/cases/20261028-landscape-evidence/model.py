import Rhino, System, math, json
from System.Drawing import Color
G=Rhino.Geometry
assert doc.RuntimeSerialNumber==268435458
assert doc.Objects.Count==0
root=Rhino.DocObjects.Layer(); root.Name='AI建模'; root.Color=Color.White
ri=doc.Layers.Add(root)
def layer(name):
 l=Rhino.DocObjects.Layer(); l.Name=name; l.ParentLayerId=doc.Layers[ri].Id; l.Color=Color.White
 return doc.Layers.Add(l)
rail=layer('景观-白色栏杆'); fish=layer('景观-白色鱼雕塑')
r=Rhino.DocObjects.Layer(); r.Name='ref'; ref=doc.Layers.Add(r)
r=Rhino.DocObjects.Layer(); r.Name='text'; r.ParentLayerId=doc.Layers[ref].Id; r.IsVisible=False; r.SetPersistentVisibility(False); doc.Layers.Add(r)
mat=Rhino.DocObjects.Material(); mat.Name='白色烤漆'; mat.DiffuseColor=Color.FromArgb(248,248,245); mi=doc.Materials.Add(mat)
def attr(li):
 a=Rhino.DocObjects.ObjectAttributes(); a.LayerIndex=li; a.ObjectColor=Color.White; a.ColorSource=Rhino.DocObjects.ObjectColorSource.ColorFromObject; a.MaterialIndex=mi; a.MaterialSource=Rhino.DocObjects.ObjectMaterialSource.MaterialFromObject; a.SetUserString('run_id','south-fish-20261028'); return a
ids=[]; solids=[]
def block(name,geos,li,xf):
 for b in geos:
  assert b.IsValid and b.IsSolid, name
  assert len(b.DuplicateNakedEdgeCurves(True,True))==0
 solids.extend(geos)
 ix=doc.InstanceDefinitions.Add(name,'参考照片比例建模；单位mm',G.Point3d.Origin,geos,[attr(li) for g in geos]); assert ix>=0
 oid=doc.Objects.AddInstanceObject(ix,xf,attr(li)); ids.append(str(oid)); return ix
unit=G.Cylinder(G.Circle(G.Plane.WorldXY,30),1000).ToBrep(True,True)
ix=block('XF_栏杆_D60_H1000',[unit],rail,G.Transform.Scale(G.Plane.WorldXY,1,1,1.23))
for i in range(1,49):
 x=i*250.; h=1000+230*math.cos(i*math.pi/12.)+70*math.sin(i*.4)
 xf=G.Transform.Translation(x,0,0)*G.Transform.Scale(G.Plane.WorldXY,1,1,h/1000.)
 ids.append(str(doc.Objects.AddInstanceObject(ix,xf,attr(rail))))
def pt(x,z):return G.Point3d(x,0,z)
def lens(scale=1):
 upper=G.BezierCurve([pt(0,0),pt(150,100),pt(340,-5),pt(550,60)]).ToNurbsCurve()
 lower=G.BezierCurve([pt(550,60),pt(350,-200),pt(180,-200),pt(0,0)]).ToNurbsCurve()
 c=G.Curve.JoinCurves([upper,lower],.01)[0]
 c.Transform(G.Transform.Scale(pt(260,-40),scale)); assert c.IsClosed
 return c
outer=lens(); inner=lens(.76)
faces=G.Brep.CreatePlanarBreps([outer,inner],.01); assert len(faces)==1
body=faces[0].Faces[0].CreateExtrusion(G.LineCurve(G.Point3d.Origin,G.Point3d(0,35,0)),True)
# Tapered forked tail, two closed ribbon solids
geos=[body]
for coords in [[(530,55),(655,100),(570,58),(610,5),(595,0)],[(530,55),(595,0),(610,5),(570,58)]]:
 points=[pt(x,z) for x,z in coords]; points.append(points[0]); c=G.PolylineCurve(points)
 b=G.Surface.CreateExtrusion(c,G.Vector3d(0,35,0)).ToBrep().CapPlanarHoles(.01); geos.append(b)
positions=[(2400,1850,.95),(3200,1780,.88),(3800,1460,1.0),(4600,2180,.9),(5100,2400,1.06),(5700,1850,.9),(6300,2330,1.05),(6900,1510,.9),(7500,1990,.95),(8100,2320,1.08),(8700,1640,1.0),(9600,1820,1.04),(10400,1640,.9)]
fi=None
for n,(x,z,s) in enumerate(positions):
 xf=G.Transform.Translation(x-260*s,0,z)*G.Transform.Scale(G.Point3d.Origin,s)
 if fi is None: fi=block('XF_镂空鱼形_白色雕塑',geos,fish,xf)
 else: ids.append(str(doc.Objects.AddInstanceObject(fi,xf,attr(fish))))
 stem=G.Cylinder(G.Circle(G.Plane.WorldXY,13),z-125*s).ToBrep(True,True)
 block('XF_鱼支杆_%02d'%(n+1),[stem],fish,G.Transform.Translation(x,-0,0))
# Audit all geometry definitions before delivery
for oid in ids: doc.Objects.FindId(System.Guid(oid)).Select(True)
open('/tmp/south-fish-20261028/ids.json','w').write(json.dumps(ids))
views=[]
for v in doc.Views:
 views.append({'name':v.ActiveViewport.Name,'id':str(v.ActiveViewport.Id)})
doc.Views.Redraw()
result={'instances':len(ids),'rail_posts':49,'fish':13,'supports':13,'definition_solid_count':len(solids),'all_valid_closed':True,'views':views,'active_serial':doc.RuntimeSerialNumber}
