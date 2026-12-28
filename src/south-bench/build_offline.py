from pathlib import Path
import math
import rhino3dm as r

root = Path(__file__).resolve().parent
model = r.File3dm()
model.Settings.ModelUnitSystem = r.UnitSystem.Millimeters
model.Settings.ModelAbsoluteTolerance = 0.01
P, V = r.Point3d, r.Vector3d
steel, timber = (34, 40, 45, 255), (156, 89, 46, 255)
wood_boxes = [(0,4800,-390,0,405,445)]
post_boxes = [(-46,46,-252,-148,0,8),(-25,25,-225,-175,8,365),(-20,20,-363,-17,365,405)]
stringer_boxes = [(60,4740,-72,-22,378,405)]
posts = [150+750*i for i in range(7)]
ribs = [150+375*i for i in range(13)]
axis = r.Arc(P(0,-44,395), P(0,138,547), P(0,216,825))

def box(bounds):
    x0,x1,y0,y1,z0,z1=bounds
    return r.Brep.CreateFromBoundingBox(r.BoundingBox(P(x0,y0,z0),P(x1,y1,z1)))

def radial(point, offset, x=-13):
    scale = 1 + offset/axis.Radius
    return P(x, axis.Center.Y+(point.Y-axis.Center.Y)*scale,
             axis.Center.Z+(point.Z-axis.Center.Z)*scale)

def rib():
    points = [axis.StartPoint,axis.MidPoint,axis.EndPoint]
    outer = r.Arc(*(radial(p,13) for p in points))
    inner = r.Arc(*(radial(p,-13) for p in reversed(points)))
    curve = r.PolyCurve()
    assert curve.Append(outer) and curve.Append(r.Line(outer.EndPoint,inner.StartPoint))
    assert curve.Append(inner) and curve.Append(r.Line(inner.EndPoint,outer.StartPoint))
    assert curve.IsClosed and curve.IsValid
    plane = r.Plane(P(-13,0,0),V(0,1,0),V(0,0,1))
    extrusion = r.Extrusion.CreateWithPlane(curve,plane,26,True)
    return extrusion.ToBrep(True)

def block(name, solids, color, material_name, positions):
    assert all(b.IsSolid and b.IsValid and b.IsManifold for b in solids), name
    material = r.Material()
    material.Name = material_name
    material.DiffuseColor = color
    index = model.Materials.Add(material)
    layer = r.Layer()
    layer.Name = name
    layer.Color = color
    layer.RenderMaterialIndex = index
    attr = r.ObjectAttributes()
    attr.LayerIndex = model.Layers.Add(layer)
    attr.MaterialIndex = index
    attr.MaterialSource = r.ObjectMaterialSource.MaterialFromObject
    attr.Name = name
    idef_index = model.InstanceDefinitions.Add(name,name,'','',P(0,0,0),
                                               tuple(solids),tuple(attr for _ in solids))
    assert idef_index >= 0
    idef = model.InstanceDefinitions.FindIndex(idef_index)
    for x in positions:
        ref = r.InstanceReference(idef.Id,r.Transform.Translation(x,0,0))
        model.Objects.AddInstanceObject(ref,attr)

def main():
    block('Seat - timber plank',list(map(box,wood_boxes)),timber,'Warm brown wood finish',[0])
    block('Post - steel support',list(map(box,post_boxes)),steel,'Black powder-coated steel',posts)
    block('Backrest - lower steel stringer',list(map(box,stringer_boxes)),steel,'Black powder-coated steel',[0])
    block('Backrest - curved steel rib',[rib()],steel,'Black powder-coated steel',ribs)
    circle = r.Circle(29)
    circle.Plane = r.Plane(P(0,216,825),V(1,0,0))
    cylinder = r.Cylinder(circle,4800)
    block('Backrest - upper steel rail',[r.Brep.CreateFromCylinder(cylinder,True,True)],
          steel,'Black powder-coated steel',[0])
    for name in ('Perspective','Top'):
        vp = r.ViewportInfo.DefaultTop()
        vp.SetScreenPort((0,0,1600,900))
        if name == 'Perspective':
            target = P(2400,-70,415)
            vp.SetCameraLocation(P(-1250,-5750,2850))
            vp.SetCameraDirection(V(3650,5680,-2435))
            vp.SetCameraUp(V(0,0,1))
            assert vp.ChangeToPerspectiveProjection(7200,True,50)
            vp.SetCameraLocation(P(-1250,-5750,2850))
            assert vp.SetFrustum(-39,39,-21.9375,21.9375,100,18000)
        else:
            target = P(2400,-72.5,0)
            vp.SetCameraLocation(P(2400,-72.5,6000))
            assert vp.SetFrustum(-2700,2700,-1518.75,1518.75,1,11000)
        vp.TargetPoint = target
        assert vp.IsValid
        info = r.ViewInfo()
        info.Name = name
        info.Viewport = vp
        model.Views.Add(info)
        model.NamedViews.Add(info)
    path = root/'20261201-南方某小学-景观长椅.3dm'
    assert model.Write(str(path),8)
    saved = r.File3dm.Read(str(path))
    assert saved.ArchiveVersion == 80
    saved_views = {v.Name:v.Viewport for v in saved.Views}
    assert all(v.IsValid for v in saved_views.values()) and saved_views["Perspective"].IsPerspectiveProjection
    definitions = {d.Id:d for d in saved.InstanceDefinitions}
    members = {o.Attributes.Id:o for o in saved.Objects if isinstance(o.Geometry,r.Brep)}
    instances = [o for o in saved.Objects if isinstance(o.Geometry,r.InstanceReference)]
    assert len(definitions)==5 and len(members)==7 and len(instances)==23
    assert len(list(saved.Objects))==len(members)+len(instances)
    assert set(members)=={guid for d in definitions.values() for guid in d.GetObjectIds()}
    for o in members.values():
        assert o.Geometry.IsValid and o.Geometry.IsSolid and o.Geometry.IsManifold
    boxes = []
    for o in instances:
        for guid in definitions[o.Geometry.ParentIdefId].GetObjectIds():
            b = members[guid].Geometry.Duplicate()
            assert b.Transform(o.Geometry.Xform) and b.IsSolid
            if o.Attributes.Name != "Backrest - curved steel rib":
                boxes.append(b.GetBoundingBox())
            else:
                for edge in b.Edges:
                    points = [edge.PointAt(edge.Domain.T0 + (edge.Domain.T1-edge.Domain.T0)*i/64) for i in range(65)]
                    assert all(0 <= p.X <= 4800 and -390 <= p.Y <= 245 and 0 <= p.Z <= 854 for p in points)
    lower = tuple(round(min(getattr(b.Min,d) for b in boxes),4) for d in 'XYZ')
    upper = tuple(round(max(getattr(b.Max,d) for b in boxes),4) for d in 'XYZ')
    assert lower == (0,-390,0) and upper == (4800,245,854), (lower,upper)
    print(f'{path.name}: format {saved.ArchiveVersion}; {len(definitions)} blocks; '
          f'{len(instances)} instances; {len(members)} valid closed Brep definitions; bounds {lower} to {upper}')

if __name__ == '__main__':
    main()
