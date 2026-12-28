import Rhino,System,json,os
G=Rhino.Geometry;r='.//artifacts/south-rev4-20261105/';p=json.load(open(r+'update-plan.json'));rows=json.load(open(r+'baseline.json'));box=G.BoundingBox(G.Point3d(80000,87500,-20000),G.Point3d(101200,104000,40000));cutter=G.Box(box).ToBrep();parts=Rhino.FileIO.File3dm.Read(r+'verified-parts.3dm');remove=set();replace=[];qa=[]
def inside(b):return b.Min.X>=80000-.01 and b.Max.X<=101200+.01 and b.Min.Y>=87500-.01 and b.Max.Y<=104000+.01
def overlap(b):return b.Max.X>80000 and b.Min.X<101200 and b.Max.Y>87500 and b.Min.Y<104000
def keep(g,o,zone):
 if not g.IsValid:raise Exception('Invalid modified '+str(o.Id))
 a=o.Attributes.Duplicate();a.SetUserString('AIRevision','4');a.SetUserString('BuildingZone',zone);a.SetUserString('PreviousObject',str(o.Id));a.SetUserString('TargetLayerIndex',str(a.LayerIndex));parts.Objects.Add(g,a)
for row in rows:
 o=doc.Objects.FindId(System.Guid(row['id']));a=o.Attributes;f=a.GetUserString('AIFloor');role=a.GetUserString('AIRole');b=o.Geometry.GetBoundingBox(True)
 if role=='column_solid':
  dorm=f in p['floors'] and inside(b);h=3600 if dorm else float(a.GetUserString('FloorHeight'));oldz=b.Min.Z;newz=p['floors'][f]['z'] if dorm else oldz
  if abs((b.Max.Z-b.Min.Z)-h)<.001 and abs(newz-oldz)<.001:continue
  g=o.Geometry.Duplicate();xf=G.Transform.Identity;xf.M22=h/(b.Max.Z-b.Min.Z);xf.M23=newz-oldz*xf.M22;g.Transform(xf)
  if not g.IsValid or not g.IsSolid:raise Exception('bad column')
  aa=o.Attributes.Duplicate();aa.SetUserString('FloorHeight',str(h));aa.SetUserString('FloorBase',str(newz));aa.SetUserString('HeightBasis','Current storey height');oattr=o.Attributes;o.Attributes=aa;keep(g,o,'Dormitory' if dorm else 'Teaching');o.Attributes=oattr;remove.add(str(o.Id));continue
 if f not in p['floors']:continue
 d=p['floors'][f];dz=d['z']-d['old_z']
 if role in ['slab_finish_200','slab_structure_100']:remove.add(str(o.Id));continue
 if role=='wall_solid' and overlap(b):
  if not inside(b):
   rem=G.Brep.CreateBooleanDifference(o.Geometry,cutter,.01)
   if rem is None or any(not q.IsValid or not q.IsSolid for q in rem):raise Exception('Wall cut failed '+str(o.Id))
   for q in rem:keep(q,o,'Teaching')
   qa.append({'cut_wall':str(o.Id),'remaining_parts':len(rem)})
  remove.add(str(o.Id));continue
 if role in ['door_plane','window_plane','railing_plane'] and overlap(b):
  if not inside(b):
   if role!='railing_plane':continue
   split=o.Geometry.Split(cutter,.01)
   if not split:continue
   ar=G.AreaMassProperties.Compute(o.Geometry).Area;total=sum(G.AreaMassProperties.Compute(q).Area for q in split)
   if abs(ar-total)>max(.1,ar*1e-6):raise Exception('Rail split area mismatch')
   for q in split:
    cen=q.GetBoundingBox(True).Center;isin=80000<cen.X<101200 and 87500<cen.Y<104000
    if isin:q.Transform(G.Transform.Translation(0,0,dz))
    keep(q,o,'Dormitory' if isin else 'Teaching')
   remove.add(str(o.Id));continue
  if dz==0 and role!='window_plane':continue
  g=o.Geometry.Duplicate()
  xf=G.Transform.Translation(0,0,dz)
  if role=='window_plane':
   scale=G.Transform.Identity;scale.M22=1750/(b.Max.Z-b.Min.Z);scale.M23=b.Min.Z*(1-scale.M22);xf=xf*scale
  g.Transform(xf);keep(g,o,'Dormitory');remove.add(str(o.Id))
assert not os.path.exists(r+'all-parts.3dm');assert parts.Write(r+'all-parts.3dm',8)
json.dump({'remove_ids':list(remove),'qa':qa,'parts':parts.Objects.Count},open(r+'change-plan.json','w'),indent=2);result={'remove':len(remove),'parts':parts.Objects.Count,'qa':qa}
