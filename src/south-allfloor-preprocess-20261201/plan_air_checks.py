from pathlib import Path
import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

root = Path(__file__).resolve().parent
plans = json.loads((root / 'solid-plan-axis-clipped.json').read_text())
checks = []
for floor, plan in plans.items():
    for region in plan['full_material']:
        for ring in region['holes']:
            room = Polygon(ring)
            if room.is_valid and room.area > 1:
                point = room.representative_point()
                checks.append([floor, 'room', point.x, point.y])
    for role, axis_key, region_key in (
        ('door', 'doors', 'door_opening_regions'),
        ('window', 'window_axes', 'window_regions'),
    ):
        openings = unary_union([Polygon(r['outer'], r['holes']) for r in plan[region_key]])
        for span, (a, b) in enumerate(plan[axis_key]):
            axis = LineString([a, b])
            x, y = axis.interpolate(.5, normalized=True).coords[0]
            nx, ny = (a[1]-b[1])/axis.length, (b[0]-a[0])/axis.length
            across = LineString([(x-2000*nx,y-2000*ny),(x+2000*nx,y+2000*ny)])
            cut = openings.intersection(across)
            intervals = [cut] if cut.geom_type == 'LineString' else [l for l in getattr(cut,'geoms',[]) if l.geom_type == 'LineString']
            local = [l for l in intervals if l.distance(Point(x,y)) < .01 and l.length > .02]
            if len(local) != 1:
                checks.append([floor, 'axis_unresolved', role, span, x, y])
                continue
            for fraction in (.1,.5,.9):
                p = local[0].interpolate(fraction,normalized=True)
                checks.append([floor, role, p.x, p.y])
(root / 'air-checks.json').write_text(json.dumps(checks))
