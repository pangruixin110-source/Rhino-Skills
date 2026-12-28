#!/usr/bin/env python3
"""Plan horizontal polygonal ceiling strips without modifying a Rhino document.

Requires Shapely. All dimensions share the input model unit. angle is radians.
Use plan(...) from Python; --self-test checks representative geometry invariants.
"""
import argparse
import math

def plan(loops, width, height, gap, trim_width, trim_height,
         angle=0.0, tolerance=0.01):
    from shapely.geometry import Polygon, box
    from shapely.affinity import rotate, translate
    from shapely.ops import unary_union
    if not loops or min(width, height, trim_width, trim_height, tolerance) <= 0 or gap < 0:
        raise ValueError("Expected nonempty rings and positive dimensions (gap >= 0)")
    values = [width, height, gap, trim_width, trim_height, angle, tolerance]
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Nonfinite parameter")
    origin = tuple(loops[0][0])
    if len(origin) != 3:
        raise ValueError("Expected XYZ coordinates")
    ox, oy, z = origin
    rings = []
    for loop in loops:
        if len(loop) < 4 or any(len(p) != 3 for p in loop):
            raise ValueError("Expected closed XYZ rings")
        if any(not all(math.isfinite(v) for v in p) for p in loop):
            raise ValueError("Nonfinite coordinate")
        if any(abs(p[2] - z) > tolerance for p in loop):
            raise ValueError("Only coplanar horizontal input supported")
        if math.dist(loop[0], loop[-1]) > tolerance:
            raise ValueError("Open boundary")
        coords = [(p[0]-ox, p[1]-oy) for p in loop]
        coords[-1] = coords[0]
        ring = Polygon(coords)
        if not ring.is_valid or ring.area <= tolerance**2:
            raise ValueError("Invalid boundary ring")
        rings.append(ring)
    # Disjoint or strictly nested rings only. Odd/even nesting allows islands.
    for i, a in enumerate(rings):
        for b in rings[i+1:]:
            if a.boundary.intersects(b.boundary) or (
                a.intersects(b) and not a.contains(b) and not b.contains(a)
            ):
                raise ValueError("Crossing/touching boundary rings")
    area = rings[0]
    for ring in rings[1:]:
        area = area.symmetric_difference(ring)
    region = rotate(area, -angle, origin=(0, 0), use_radians=True)
    core = region.buffer(-trim_width, join_style=2)
    if core.is_empty:
        raise ValueError("Trim consumes the region")
    trim = region.difference(core)
    def polygons(g):
        if g.is_empty:
            return []
        if g.geom_type == "Polygon":
            return [g]
        if hasattr(g, "geoms"):
            return [p for child in g.geoms for p in polygons(child)]
        return []
    pieces = []
    local_items = []
    def add(g, role, h):
        for polygon in polygons(g):
            if polygon.area <= tolerance**2:
                continue
            local_items.append((role, polygon))
            world = translate(rotate(polygon, angle, origin=(0, 0),
                                     use_radians=True), ox, oy)
            pieces.append({"role": role, "height": h,
                           "outer": list(world.exterior.coords),
                           "holes": [list(r.coords) for r in world.interiors]})
    add(trim, "trim", trim_height)
    a, b, c, d = core.bounds
    pitch = width + gap
    centers = {}
    for role, lo, hi in [("horizontal", b, d), ("vertical", a, c)]:
        n = int(math.floor((hi-lo-width)/pitch))+1
        centers[role] = []
        if n <= 0:
            continue
        start = (hi+lo-(n-1)*pitch)/2
        for i in range(n):
            v = start+i*pitch
            centers[role].append(v)
            strip = (box(a-width, v-width/2, c+width, v+width/2)
                     if role == "horizontal"
                     else box(v-width/2, b-width, v+width/2, d+width))
            add(core.intersection(strip), role, height)
    bars = [p for role, p in local_items if role != "trim"]
    if not bars:
        raise ValueError("No strips fit the region")
    outside = sum(p.difference(region).area for _, p in local_items)
    overlap = sum(p.intersection(trim).area for p in bars)
    contact = max(p.distance(trim) for p in bars)
    counts = {role: sum(r == role for r, _ in local_items)
              for role in ("trim", "horizontal", "vertical")}
    # Dimensional area tolerance; caller still verifies Rhino readback.
    area_tolerance = max(tolerance**2, region.length*tolerance)
    if outside > area_tolerance or overlap > area_tolerance or contact > tolerance:
        raise ValueError("Plan failed containment/contact verification")
    return {"z": z, "origin": [ox, oy], "angle": angle, "pitch": pitch,
            "parameters": dict(width=width, height=height, gap=gap,
                               trim_width=trim_width, trim_height=trim_height),
            "items": pieces, "centers_local": centers,
            "verification": dict(counts=counts, region_area=region.area,
                                 core_area=core.area, trim_area=trim.area,
                                 outside_area=outside, trim_overlap_area=overlap,
                                 max_contact_distance=contact,
                                 core_components=len(polygons(core)))}

def self_test():
    from shapely.geometry import Polygon
    from shapely.affinity import rotate, translate
    def ring(x0,y0,x1,y1,z=3500):
        return [[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z],[x0,y0,z]]
    outer = ring(0,0,5000,4000)
    hole = ring(1800,1400,3200,2600)
    args = dict(width=30,height=90,gap=100,trim_width=200,trim_height=100)
    basic = plan([outer,hole], **args)
    shuffled = plan([hole[::-1],outer[::-1]], **args)
    assert abs(basic["verification"]["region_area"] -
               shuffled["verification"]["region_area"]) < 1e-6
    assert basic["verification"]["counts"] == shuffled["verification"]["counts"]
    assert basic["pitch"] == 130
    for centers in basic["centers_local"].values():
        assert all(abs((b-a)-30-100) < 1e-8 for a,b in zip(centers,centers[1:]))
    transformed = []
    angle = .31
    for source in [outer,hole]:
        poly = translate(rotate(Polygon([p[:2] for p in source]), angle,
                                origin=(0,0), use_radians=True),
                         -2800000,-114000)
        transformed.append([[x,y,3500] for x,y in poly.exterior.coords])
    large = plan(transformed, angle=angle, **args)
    assert abs(large["verification"]["core_area"] -
               basic["verification"]["core_area"]) < .01
    for result in [basic,shuffled,large]:
        assert result["verification"]["outside_area"] < .01
        assert result["verification"]["trim_overlap_area"] < .01
        assert result["verification"]["max_contact_distance"] < .01
        for item in result["items"]:
            assert item["height"] == (100 if item["role"] == "trim" else 90)
    # Island in a hole: odd/even containment creates a second filled component.
    island = plan([outer,hole,ring(2100,1700,2900,2300)], **args)
    assert abs(island["verification"]["region_area"] -
               basic["verification"]["region_area"]-480000) < 1e-6
    rejected = 0
    for bad in [[outer[:-1]], [outer,ring(4900,100,5500,500)],
                [outer,ring(50,50,500,500,z=3600)]]:
        try:
            plan(bad, **args)
        except ValueError:
            rejected += 1
    assert rejected == 3
    return {"passed":True,"cases":["hole","reversed-and-reordered",
            "large-translated-rotated","island","invalid-input-rejection"]}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    opt = parser.parse_args()
    if opt.self_test:
        import json
        print(json.dumps(self_test()))
    else:
        parser.print_help()
