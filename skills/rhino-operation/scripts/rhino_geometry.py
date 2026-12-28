"""Load inside Rhino Python. Geometry-only helpers; no document mutations."""
import re
import Rhino
G = Rhino.Geometry


def decode_cad_name(value):
    """Decode legacy CAD GBK escapes for matching; never rename source layers."""
    return re.sub(r'\\M\+5([0-9A-Fa-f]{4})',
                  lambda m: bytes.fromhex(m.group(1)).decode('gbk'), value)


def xyz_bounds(geometry):
    b = geometry.GetBoundingBox(True)
    return [[b.Min.X, b.Min.Y, b.Min.Z], [b.Max.X, b.Max.Y, b.Max.Z]]


def project_curve_xy(curve):
    c = curve.DuplicateCurve()
    if not c.Transform(G.Transform.PlanarProjection(G.Plane.WorldXY)):
        raise ValueError('Cannot project curve to WorldXY')
    return c


def rectangle_points(curve, tolerance=0.01):
    """Require a simple four-sided planar rectangle, independent of winding."""
    c = project_curve_xy(curve)
    ok, poly = c.TryGetPolyline()
    if not ok or not c.IsClosed:
        raise ValueError('Expected a closed polyline rectangle')
    pts = list(poly)
    if len(pts) != 5 or pts[0].DistanceTo(pts[-1]) > tolerance:
        raise ValueError('Expected exactly four rectangle edges')
    pts = pts[:4]
    vec = [pts[(i + 1) % 4] - pts[i] for i in range(4)]
    lens = [v.Length for v in vec]
    if min(lens) <= tolerance:
        raise ValueError('Degenerate rectangle')
    for i in range(4):
        # Dot product normalized to physical distance; compare against tolerance.
        if abs(vec[i] * vec[(i + 1) % 4]) / max(lens[i], lens[(i + 1) % 4]) > tolerance:
            raise ValueError('Adjacent rectangle edges are not perpendicular')
        if abs(lens[i] - lens[(i + 2) % 4]) > tolerance:
            raise ValueError('Opposite rectangle edges differ')
    return pts


def transformed_rectangle(local_outline, transform, tolerance=0.01):
    """Transform a verified local outer rectangle, including rotated instances."""
    c = local_outline.DuplicateCurve()
    if not c.Transform(transform):
        raise ValueError('Instance transform failed')
    b = c.GetBoundingBox(True)
    if b.Max.Z - b.Min.Z > tolerance:
        raise ValueError('Window is tilted; flattening requires task-specific review')
    rectangle_points(c, tolerance)
    return project_curve_xy(c)


def extrude_world_z(curve, height, base_z=0.0, solid=False, tolerance=0.01):
    if height <= 0:
        raise ValueError('Height must be positive')
    c = project_curve_xy(curve)
    if solid and not c.IsClosed:
        raise ValueError('Solid extrusion needs a closed profile')
    surface = G.Surface.CreateExtrusion(c, G.Vector3d(0, 0, height))
    if surface is None:
        raise ValueError('Extrusion failed')
    brep = surface.ToBrep()
    if solid:
        brep = brep.CapPlanarHoles(tolerance)
        if brep is None or not brep.IsSolid:
            raise ValueError('Cannot cap extrusion as a solid')
    if not brep.Transform(G.Transform.Translation(0, 0, base_z)):
        raise ValueError('Cannot place extrusion')
    b = brep.GetBoundingBox(True)
    if not brep.IsValid or abs(b.Min.Z - base_z) > tolerance or abs(b.Max.Z - base_z - height) > tolerance:
        raise ValueError('Invalid extrusion or wrong Z range')
    return brep


def window_geometry(outline, wall_height, sill_height, head_height, tolerance=0.01):
    """Return c/l1/window face/two solids; all explicit world +Z."""
    if min(sill_height, head_height) <= 0 or wall_height <= sill_height + head_height:
        raise ValueError('Invalid wall/sill/head dimensions')
    pts = rectangle_points(outline, tolerance)
    edges = [G.Line(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    # Pick opposite edges as a pair; also handles square profiles.
    short = 0 if edges[0].Length <= edges[1].Length else 1
    line = G.LineCurve(edges[short].PointAt(.5), edges[short + 2].PointAt(.5))
    profile = G.PolylineCurve(pts + [pts[0]])
    return {
        'window_profile': profile,
        'window_l1': line,
        'surface_windows': extrude_world_z(line, wall_height - sill_height - head_height, sill_height, False, tolerance),
        'window_lower': extrude_world_z(profile, sill_height, 0, True, tolerance),
        'window_upper': extrude_world_z(profile, head_height, wall_height - head_height, True, tolerance),
    }


def self_test():
    """Exercise both windings, rotation and refusal of non-rectangles in memory."""
    import math
    tests = 0
    pts = [G.Point3d(0, 0, 0), G.Point3d(6000, 0, 0),
           G.Point3d(6000, 200, 0), G.Point3d(0, 200, 0)]
    for winding in [pts, list(reversed(pts))]:
        c = G.PolylineCurve(winding + [winding[0]])
        for angle in [0, math.pi / 6]:
            rotated = transformed_rectangle(c, G.Transform.Rotation(angle, G.Vector3d.ZAxis, G.Point3d.Origin))
            made = window_geometry(rotated, 4800, 900, 650)
            assert abs(made['window_l1'].GetLength() - 6000) < .01
            for key, z0, z1 in [('surface_windows', 900, 4150), ('window_lower', 0, 900), ('window_upper', 4150, 4800)]:
                b = xyz_bounds(made[key])
                assert abs(b[0][2] - z0) < .01 and abs(b[1][2] - z1) < .01
            assert made['window_lower'].IsSolid and made['window_upper'].IsSolid
            tests += 1
    bad = G.PolylineCurve([G.Point3d(0,0,0), G.Point3d(100,0,0), G.Point3d(90,20,0), G.Point3d(0,20,0), G.Point3d(0,0,0)])
    try:
        rectangle_points(bad)
    except ValueError:
        tests += 1
    else:
        raise AssertionError('Nonrectangular shape was accepted')
    assert decode_cad_name(r'\M+5BDA8-\M+5C7BD-\M+5D7A9') == '建-墙-砖'
    return {'passed': tests + 1, 'document_mutations': 0}
