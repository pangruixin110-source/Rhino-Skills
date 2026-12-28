"""Maintenance checks. Offline: python verify.py [--fixtures NEW_JSON].
Inside Rhino: import this file and call run_native(json_loaded_fixtures).
All native geometry is in memory; no documents or user objects are changed.
"""
import copy
import importlib.util
from pathlib import Path


def load(name):
    path = Path(__file__).resolve().parent / (name + '.py')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixtures():
    from shapely.geometry import box
    planner = load('plan_stages')

    def serial(g):
        ps = [g] if g.geom_type == 'Polygon' else list(g.geoms)
        return [{'outer': list(p.exterior.coords), 'holes': [list(h.coords) for h in p.interiors]} for p in ps]

    def lv(z0, z1, g):
        return {'z0': z0, 'z1': z1, 'polygons': serial(g)}

    slab = box(0, 0, 4000, 3000).difference(box(1000, 1000, 2000, 2000))
    wall = box(0, 0, 4000, 200)
    door, window = box(1000, -1, 2000, 201), box(2700, -1, 3400, 201)
    cases = [
        {'name': 'slab-hole', 'levels': [lv(0, 300, slab)], 'solids': 1, 'origin': [0, 0, 0],
         'probes': [[1500, 1500, 150, False], [500, 500, 150, True]]},
        {'name': 'staged-wall-door-window', 'levels': [
            lv(0, 900, wall.difference(door)), lv(900, 2200, wall.difference(door.union(window))),
            lv(2200, 2400, wall.difference(window)), lv(2400, 3300, wall)],
         'solids': 1, 'origin': [80547, 87816, 8600],
         'probes': [[1500, 100, 1100, False], [1500, 100, 2500, True],
                    [3000, 100, 600, True], [3000, 100, 1500, False], [3000, 100, 2800, True]]},
        {'name': 'two-disjoint-solids', 'levels': [lv(0, 300, box(0, 0, 1000, 1000).union(box(2000, 0, 3000, 1000)))],
         'solids': 2, 'origin': [0, 0, 0], 'probes': [[1500, 500, 100, False]]}]
    # Separate holes and a concave empty region guard against bbox/centroid shortcuts.
    from shapely.geometry import Polygon
    holes = box(0,0,6000,4000).difference(box(500,500,1500,1500).union(box(3500,500,5500,3500)))
    concave = Polygon([(500,500),(4500,500),(4500,1200),(1500,1200),(1500,3500),(500,3500),(500,500)])
    cases.extend([
        {'name':'multiple-holes','levels':[lv(0,200,holes)],'solids':1,'origin':[0,0,0],
         'probes':[[1000,1000,100,False],[4500,2000,100,False],[2500,2000,100,True]]},
        {'name':'concave-hole','levels':[lv(0,200,box(0,0,6000,4000).difference(concave))],
         'solids':1,'origin':[0,0,0],
         'probes':[[1000,3000,100,False],[4000,800,100,False],[4000,3000,100,True]]}])
    for case in cases:
        case['component'] = planner.plan_stages(case.pop('levels'))
    rejected = 0
    bad = copy.deepcopy(cases[0]['component']['levels'])
    bad[0]['polygons'][0]['outer'] = [(0, 0), (2, 2), (0, 2), (2, 0), (0, 0)]
    for levels in [bad, [{'z0': 2, 'z1': 1, 'polygons': []}], []]:
        try:
            planner.plan_stages(levels)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError('Invalid plan accepted')
    # Analytic slab material volume, independent of native mass properties.
    assert abs(cases[0]['component']['expected_volume'] - 11000000 * 300) < 1e-6
    return cases, {'planner_cases': len(cases), 'invalid_plans_rejected': rejected}


def run_native(cases):
    import Rhino
    G = Rhino.Geometry
    api = load('planar_solids')
    reports, probes = [], 0
    for case in cases:
        breps, report = api.build_staged_shell(case['component'], case['origin'], .01, case['solids'])
        for x, y, z, expected in case.get('probes', []):
            origin = case['origin']
            p = G.Point3d(x + origin[0], y + origin[1], z + origin[2])
            assert any(b.IsPointInside(p, .01, True) for b in breps) == expected, (case['name'], x, y, z)
            probes += 1
        reports.append({'name': case['name'], **report})
    pts = [G.Point3d(x, 0, z) for x, z in [(0, 0), (0, 150), (300, 150),
           (300, 300), (600, 300), (600, 450), (900, 450), (900, 150), (0, -300), (0, 0)]]
    stair, report = api.extrude_profile(G.PolylineCurve(pts), G.Vector3d(0, 1200, 0), .01)
    assert stair.GetBoundingBox(True).Max.Y == 1200
    reports.append({'name': 'stair-profile', **report})
    rejected = 0
    bad = copy.deepcopy(cases[0]['component'])
    bad['expected_volume'] *= 1.1
    missing = copy.deepcopy(cases[0]['component'])
    missing['caps'] = missing['caps'][:-1]
    actions = [lambda: api.build_staged_shell(bad), lambda: api.build_staged_shell(missing),
               lambda: api.extrude_profile(G.PolylineCurve(pts[:-1]), G.Vector3d(0, 1200, 0)),
               lambda: api.extrude_profile(G.Circle(100).ToNurbsCurve(), G.Vector3d(0, 0, 300))]
    for action in actions:
        try:
            action()
        except ValueError:
            rejected += 1
        else:
            raise AssertionError('Invalid geometry accepted')
    return {'passed': True, 'native_cases': len(reports), 'probes': probes,
            'invalid_geometry_rejected': rejected, 'reports': reports}


if __name__ == '__main__':
    import argparse
    import json
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fixtures')
    args = ap.parse_args()
    cases, report = fixtures()
    if args.fixtures:
        with Path(args.fixtures).open('x') as stream:
            json.dump(cases, stream, indent=2)
    print(json.dumps(report))


def run_quality_regression(fixture=None):
    """Real rejected-inner-loop cap, full shell, and adversarial air probes.

    No document changes or file writes. Fixture coordinates are a recorded
    regression input, never project defaults.
    """
    import json
    import Rhino
    G = Rhino.Geometry
    api = load('planar_solids')
    if fixture is None:
        fixture = json.loads((Path(__file__).resolve().parent.parent /
                             'references/quality-regression.json').read_text())
    p = fixture['cap']; tol = fixture['working_tolerance']
    automatic = G.Brep.CreatePlanarBreps(
        [api._ring(r, 0, tol) for r in [p['outer']]+p['holes']], tol)
    automatic_area = sum(api._area(b) for b in automatic)
    cap, cap_report = api.create_planar_cap(p, 0, tol)
    # Preserve the legacy observation without requiring future Rhino versions
    # to retain the old bug. The new cap must be correct in either case.
    legacy_mismatch = abs(automatic_area-cap_report['expected_area']) > max(
        tol**2, cap_report['expected_area']*1e-8)
    breps, shell_report = api.build_staged_shell(
        fixture['component'], fixture['origin'], tol,
        air_columns=[fixture['air_column']])
    good = api.audit_air_columns(breps,[fixture['air_column']],tol)
    full_room = G.BoundingBox(G.Point3d(0,0,0),G.Point3d(1000,1000,3000)).ToBrep()
    column = {'xy':[500,500],'z0':0,'z1':3000,'id':'empty-room'}
    filled = api.audit_air_columns([full_room],[column],.01,False)
    assert not filled['passed'] and any(f['kind']=='filled_air' for f in filled['failures'])
    ring = G.PolylineCurve([G.Point3d(x,y,1500) for x,y in
           [(0,0),(1000,0),(1000,1000),(0,1000),(0,0)]])
    membrane = G.Brep.CreatePlanarBreps(ring,.01)[0]
    opposite = membrane.DuplicateBrep(); opposite.Flip()
    cancelled = api.audit_air_columns([membrane,opposite],[column],.01,False)
    assert not cancelled['passed'] and len([f for f in cancelled['failures']
            if f['kind']=='horizontal_membrane']) == 2
    rejected = 0
    for action in [lambda: api.audit_air_columns([full_room],[column]),
                   lambda: api.audit_air_columns([membrane,opposite],[column]),
                   lambda: api.audit_air_columns(breps,[{'xy':[0,0],'z0':1,'z1':0}]),
                   lambda: api.audit_solid(full_room,.01,expected_surface_area=1)]:
        try:
            action()
        except ValueError:
            rejected += 1
        else:
            raise AssertionError('Quality failure accepted')
    return {'passed':True,'real_cap':cap_report,'legacy_cap_area':automatic_area,
            'legacy_mismatch_observed':legacy_mismatch,'real_shell':shell_report,
            'air_checks':good,'filled_room_detected':True,
            'opposing_horizontal_membranes_detected':2,
            'invalid_quality_inputs_rejected':rejected}
