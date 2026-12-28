import Rhino,System,json,os
from System.Drawing import Color
G=Rhino.Geometry;R='.//artifacts/south-stairs-20261118/';run='stairs-gf-core-20261118';S=Rhino.DocObjects.ObjectEnumeratorSettings();S.NormalObjects=True;S.HiddenObjects=True;S.LockedObjects=True
assert not any(o.Attributes.GetUserString('AIRun')==run for o in doc.Objects.GetObjectList(S))
parent=next(l for l in doc.Layers if l.Name=='AI建模' and not l.IsDeleted);l=Rhino.DocObjects.Layer();l.Name='建-楼梯';l.ParentLayerId=parent.Id;l.Color=Color.FromArgb(210,210,210);existing=next((a for a in doc.Layers if not a.IsDeleted and a.FullPath=='AI建模::建-楼梯'),None);idx=existing.Index if existing else doc.Layers.Add(l);assert idx>=0
x0=21647.9;h=4500/23.;created=[]
def add(g,name):
 assert g.IsValid and g.IsSolid;a=Rhino.DocObjects.ObjectAttributes();a.LayerIndex=idx;a.Name=name;a.SetUserString('AIRun',run);a.SetUserString('AIRole','stair_solid');a.SetUserString('AIFloor','GF');a.SetUserString('StairRiser',str(h));a.SetUserString('SourceMailUID','166');sid=doc.Objects.AddBrep(g,a);assert sid!=System.Guid.Empty;created.append(str(sid))
def flight(x,y,z,N,dy):
 # N risers, N-1 treads, last rise terminates at adjoining platform.
 p=[G.Point3d(x,y,z)]
 for i in range(N):
  p.append(G.Point3d(x,y+i*dy,z+(i+1)*h))
  if i<N-1:p.append(G.Point3d(x,y+(i+1)*dy,z+(i+1)*h))
 p.append(G.Point3d(x,y+N*dy,z+N*h));p.extend([G.Point3d(x,y+N*dy,z+N*h-300),G.Point3d(x,y,z-300),p[0]])
 c=G.PolylineCurve(p);surf=G.Surface.CreateExtrusion(c,G.Vector3d(1390,0,0));assert surf;g=surf.ToBrep().CapPlanarHoles(.01);assert g;return g
parts=[flight(x0,44660,-4500,12,-260),flight(x0+1610,42060,-4500+12*h,11,260),G.BoundingBox(G.Point3d(x0,40500,-4500+12*h-200),G.Point3d(x0+3000,42060,-4500+12*h)).ToBrep()]
for i,g in enumerate(parts):add(g,'GF至1F-楼梯核心-01-'+str(i+1))
# Keep the first checked flight in the supplied model. Slab edits follow whole-stair review.
result={'created_ids':created,'riser_count':23,'rise':4500,'riser_height':h,'lower_z':-4500,'upper_z':0,'protected_model_changed':False,'status':'first_core_built_slabs_pending'};json.dump(result,open(R+'gf-core-built.json','w'),ensure_ascii=False,indent=2);doc.Views.Redraw()
