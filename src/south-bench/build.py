import math
from System import Guid, Array
from System.Drawing import Color
import Rhino
from Rhino.Geometry import (Arc, BoundingBox, Box, Brep, Circle, Cylinder, Interval,
                            Plane, Point3d, Transform, Vector3d)
from Rhino.DocObjects import Layer, Material, ObjectAttributes, ObjectColorSource, ObjectMaterialSource

doc = __rhino_doc__
assert not list(doc.Objects), 'Expected a new, empty document'
doc.ModelUnitSystem = Rhino.UnitSystem.Millimeters
doc.ModelAbsoluteTolerance = 0.01
root = './/artifacts/south-bench'
ids = []
box_all = BoundingBox.Empty

def finish_material(name, rgb, gloss):
    color = Color.FromArgb(*rgb)
    material = Material()
    material.Name = name
    material.DiffuseColor = color
    material.Shine = gloss
    return color, doc.Materials.Add(material)

steel = finish_material('Black powder-coated steel', (34, 40, 45), 52)
wood = finish_material('Warm brown wood finish', (156, 89, 46), 18)

def box(x0, x1, y0, y1, z0, z1):
    return Box(Plane.WorldXY, Interval(x0,x1), Interval(y0,y1), Interval(z0,z1)).ToBrep()

def block(name, solids, finish, positions):
    global box_all
    color, material_index = finish
    layer = Layer()
    layer.Name = name
    layer.Color = color
    layer.RenderMaterialIndex = material_index
    index = doc.Layers.Add(layer)
    attr = ObjectAttributes()
    attr.LayerIndex = index
    attr.ColorSource = ObjectColorSource.ColorFromLayer
    attr.MaterialIndex = material_index
    attr.MaterialSource = ObjectMaterialSource.MaterialFromObject
    for solid in solids:
        assert solid.IsValid and solid.IsSolid
        assert all(edge.Valence == Rhino.Geometry.EdgeAdjacency.Interior for edge in solid.Edges)
        if solid.SolidOrientation == Rhino.Geometry.BrepSolidOrientation.Inward:
            solid.Flip()
        assert Rhino.Geometry.VolumeMassProperties.Compute(solid).Volume > 0
    definition = doc.InstanceDefinitions.Add(name, name, Point3d.Origin,
                                             Array[Brep](solids), Array[ObjectAttributes]([attr for s in solids]))
    assert definition >= 0
    attr.Name = name
    for x in positions:
        transform = Transform.Translation(x, 0, 0)
        guid = doc.Objects.AddInstanceObject(definition, transform, attr)
        assert guid != Guid.Empty
        ids.append(guid)
        box_all.Union(doc.Objects.FindId(guid).Geometry.GetBoundingBox(True))

# Continuous timber plank. The lower steel stringer carries the curved ribs.
block('Seat - timber plank', [box(0,4800,-390,0,405,445)], wood, [0])
block('Post - steel support', [
    box(-46,46,-252,-148,0,8),
    box(-25,25,-225,-175,8,365),
    box(-20,20,-363,-17,365,405),
], steel, [150,900,1650,2400,3150,3900,4650])
block('Backrest - lower steel stringer', [box(60,4740,-72,-22,378,405)], steel, [0])
arc = Arc(Point3d(0,-44,395), Point3d(0,138,547), Point3d(0,216,825))
rail = arc.ToNurbsCurve()
rib = Brep.CreatePipe(rail, 13, False, Rhino.Geometry.PipeCapMode.Flat, True, 0.01, math.radians(1))
assert len(rib) == 1
block('Backrest - curved steel rib', list(rib), steel, [150+375*i for i in range(13)])
axis = Plane(Point3d(0,216,825), Vector3d.XAxis)
handrail = Cylinder(Circle(axis, 29), 4800).ToBrep(True,True)
block('Backrest - upper steel rail', [handrail], steel, [0])

mode = Rhino.Display.DisplayModeDescription.FindByName('Shaded')
for view in doc.Views.GetViewList(True,False):
    vp = view.ActiveViewport
    vp.DisplayMode = mode
    vp.ConstructionGridVisible = False
    vp.ConstructionAxesVisible = False
    vp.WorldAxesIconVisible = False
    if vp.Name == 'Perspective':
        target = Point3d(2400,-70,410)
        vp.SetCameraLocations(target, Point3d(-750,-5750,2800))
        doc.Views.ActiveView = view
    vp.ZoomBoundingBox(box_all)
doc.Views.Redraw()
opts = Rhino.FileIO.FileWriteOptions()
opts.FileVersion = 8
assert doc.WriteFile(root + '/20261201-南方某小学-景观长椅.3dm', opts)
saved = Rhino.FileIO.File3dm.Read(root + '/20261201-南方某小学-景观长椅.3dm')
assert saved.ArchiveVersion == 80, saved.ArchiveVersion
scene = [o for o in saved.Objects if isinstance(o.Geometry, Rhino.Geometry.InstanceReferenceGeometry)]
members = [o for o in saved.Objects if isinstance(o.Geometry, Brep)]
assert sorted(o.Id for o in scene) == sorted(ids)
assert len(members) == 7 and len(list(saved.InstanceDefinitions)) == 5
assert all(o.Geometry.IsValid and o.Geometry.IsSolid and
           all(e.Valence == Rhino.Geometry.EdgeAdjacency.Interior for e in o.Geometry.Edges)
           for o in members)
assert len(list(saved.Objects)) == len(scene) + len(members)
print('Archive={} definitions={} instances={} closed_definition_breps={} bounds={}'.format(
    saved.ArchiveVersion, len(list(saved.InstanceDefinitions)), len(scene), len(members), box_all))
