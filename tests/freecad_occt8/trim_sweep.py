# SPDX-License-Identifier: LGPL-2.1-or-later
"""Exercise both material signs on either side of gyroid topology changes.

Run with the matched FreeCADCmd. Use analytical roots on all twelve edges,
independent interior sign checks, and the final uploaded vertex positions.
"""
from itertools import product
from math import acos, asin, cos, dist, hypot, pi, sin, sqrt, tau
import os
import traceback

import ImplicitOCCT as native
import Part


SOLIDS = os.getenv("IMPLICIT_SWEEP_SOLIDS") == "1"


def fraction(level, resolution):
    # For fixed x and y the variable part is a shifted sinusoid in z.
    # Its exact retained length in one period leaves a 2D midpoint rule.
    angles = [(i+.5)*tau/resolution for i in range(resolution)]
    phases = [(sin(t), cos(t)) for t in angles]
    total = 0.
    for sx, cx in phases:
        for sy, cy in phases:
            w, r = level-sx*cy, hypot(cx, sy)
            if w >= r:
                total += 1.
            elif w > -r:
                total += .5+asin(w/r)/pi
    return total / (resolution*resolution)


def check_islands(level, operation, info, estimate):
    if not sqrt(2.) < abs(level) < 1.5:
        return
    if (level > 0) == (operation == "common"):
        assert info["solid_count"] == 1 and info["shell_count"] == 9
        assert sum(s["cavity"] for s in info["shells"]) == 8
        return
    # On a half-period wall the field magnitude cannot exceed sqrt(2).
    # All eight octants contain an extremum and have equal retained
    # volume. For any bits b, the isometry of phases (mod 2*pi)
    # x_i -> (-1)**(b_i+b_{i+1}) x_i + b_i*pi preserves each product
    # sin(x_i)cos(x_{i+1}) and maps the first octant onto one of eight.
    assert info["solid_count"] == info["shell_count"] == 8
    for solid in info["solids"]:
        assert len(solid["shells"]) == 1
        lo, hi = solid["volume_lower"], solid["volume_upper"]
        assert 0. < lo <= estimate/8. <= hi, (level, lo, estimate/8., hi)
    print("Island volumes", level, operation, estimate/8., flush=True)


def check_solids(level, operation, info):
    assert info["material_validated"]
    assert info["solid_validated"] == bool(info["solid_count"])
    assert info["face_witnesses"] == info["face_count"]
    assert info["solid_count"] == len(set(info["regions"]))
    assert info["shell_count"] == len(set(info["components"]))
    assert all(s["closed"] and s["euler"] % 2 == 0 for s in info["shells"])
    assert info["volume_upper"] - info["volume_lower"] <= info["volume_tolerance"]
    # This independent quadrature is a consistency check. The kernel uses
    # analytical volume bounds from the physical equations instead.
    estimates = [1000.*fraction(level, n) for n in (128, 384)]
    if operation == "cut":
        estimates = [1000.-v for v in estimates]
    fine = estimates[-1]
    assert abs(estimates[0]-fine) < 1., estimates
    assert info["volume_lower"]-1.e-9 <= fine <= info["volume_upper"]+1.e-9, (level, fine, info["volume_lower"], info["volume_upper"])
    check_islands(level, operation, info, fine)
    print("Bulk", level, operation, info["solid_count"], info["shell_count"],
          info["volume_lower"], fine, info["volume_upper"], abs(estimates[0]-fine), flush=True)


def check_corner(level, operation, owner, info):
    if not 0. < abs(level) <= .3 or (level > 0) != (operation == "common"):
        return
    # Reflect negative Cut through the centre. In the first corner box
    # with phases in [0,a], every partial is at least cos(2a) > 0.
    # Each outer wall is beyond the level except at its axis intercept.
    # The addition formula gives sin(x+y+z) <= F <= x+y+z for the
    # unshifted gyroid. Thus the tetrahedron x+y+z <= |level| lies
    # inside and the one with x+y+z <= a encloses this entire piece.
    assert info["solid_count"] == 2
    k, a = tau/10., asin(abs(level))
    low = (abs(level)/k)**3/6.
    high = (a/k)**3/6.
    point = (abs(level)/(5.*k),)*3
    if level < 0:
        point = tuple(10.-x for x in point)
    hit = native.query_trim_solid(owner, point, 1.e-7)
    assert hit["state"] == "inside" and hit["region"] in (1, 2), hit
    corner = hit["region"]
    assert native.query_trim_solid(owner, point, 1.e-7, 3-corner)["state"] == "outside"
    region = info["solids"][corner-1]
    lo, hi = region["volume_lower"], region["volume_upper"]
    assert 0. < lo <= low <= high <= hi, (level, lo, low, high, hi)
    print("Corner", level, operation, corner, lo, low, high, hi, flush=True)


def edge_roots(level):
    # On a single-period cube every edge restricts to sin(k*t) = level.
    # The zero-level endpoints are carried by the original box vertices.
    if abs(level) > 1.:
        return []
    if level == 0.:
        return [5.]
    angle = asin(level)
    return sorted(10.*(phase % tau)/tau for phase in (angle, pi-angle))


def check_roots(box, level, owner, info):
    expected = edge_roots(level)
    modified = {name for i in range(1, 9)
                for name in native.trim_history(owner, "Vertex", i)["modified"]}
    field = set(native.trim_history(owner, "Field", 1)["generated"])
    mesh = native.trim_display(owner)
    seen = set()
    worst = 0.
    for i, edge in enumerate(box.Edges, 1):
        a, b = [v.Point for v in edge.Vertexes]
        axis, = [j for j in range(3) if a[j] != b[j]]
        generated = set(native.trim_history(owner, "Edge", i)["generated"]) - modified
        assert len(generated) == len(expected), (level, i, expected, generated)
        assert generated <= field and not seen.intersection(generated)
        seen.update(generated)
        ids = sorted((int(name.removeprefix("Vertex"))-1 for name in generated),
                     key=lambda j: info["vertices"][j][axis])
        for j, t in zip(ids, expected):
            root = list(a)
            root[axis] = t
            vertex = info["vertices"][j]
            assert dist(root, vertex) <= info["transport_bound"], (i, root, vertex)
            local = mesh["points"][mesh["vertices"][j]]
            point = [p+x for p, x in zip(mesh["origin"], local)]
            deviation = dist(root, point)
            assert deviation <= info["curve_bound"], (i, root, point)
            worst = max(worst, deviation)
            # The two roots close to a tangency can be less than one
            # tolerance apart. Check their ordering and separation as well.
            if len(expected) == 2:
                assert deviation < (expected[1]-expected[0])/2.
    assert len(seen) == 12*len(expected)
    return len(seen), worst


def gyroid(point, period=10.):
    x, y, z = (tau*t/period for t in point)
    return sin(x)*cos(y) + sin(y)*cos(z) + sin(z)*cos(x)


def octant(point):
    return tuple(t > 5. for t in point)


def facing_sheets(level):
    # Along each line the signed field before subtracting |level| equals
    # sqrt(2)*cos(t) + sin(t)^2. The internal half-period wall has roots
    # on both sides. Only one root is in the box at either outer wall.
    d = acos(sqrt(.5)+sqrt(1.5-abs(level)))*10./tau
    assert .02 < 2.*sqrt(2.)*d < .08
    lines = ((6.25, 5., 7.5, -1), (8.75, 5., 2.5, 1),
             (1.25, 0., 2.5, -1), (3.75, 0., 7.5, 1),
             (1.25, 10., 2.5, -1), (3.75, 10., 7.5, 1))
    for axis, (x, y, z, direction) in product(range(3), lines):
        points = []
        for offset in (0., -d, d):
            if 0. <= y+offset <= 10.:
                p = (x, y+offset, z+direction*offset)
                p = p[axis:]+p[:axis]
                points.append(p if level > 0 else tuple(10.-t for t in p))
        yield points[0], points[1:]


def check_gap(level, owner, regions):
    # Infer the solid in each octant independently of the surface labels.
    # A large ball may touch two solids. Each one needs its own bracket.
    assert len(regions) == len(set(regions.values())) == 8
    sign = 1 if level > 0 else -1
    roots_seen = set()
    boundaries = outside = 0
    for saddle, roots in facing_sheets(level):
        roots_seen.update(roots)
        assert all(abs(gyroid(p)-level) < 1.e-13 for p in roots)
        adjacent = {regions[octant(p)] for p in roots}
        assert len(adjacent) == len(roots)
        for point, tol in product([saddle, *roots], (.001, .1)):
            expected = adjacent
            if tol == .001:
                expected = set() if point == saddle else {regions[octant(point)]}
            for solid in range(9):  # zero queries the union
                q = native.query_trim_solid(owner, point, tol, solid)
                if not expected or (solid and solid not in expected):
                    assert q["state"] == "outside" and q["region"] == 0, (point, tol, solid, q)
                    outside += 1
                    continue
                assert q["state"] == "boundary" and q["region"] in expected, (point, tol, solid, q)
                assert solid in (0, q["region"])
                a, b = q["inside"], q["outside"]
                assert regions[octant(a)] == q["region"]
                assert all(0. < t < 10. for p in (a, b) for t in p)
                assert sign*(gyroid(a)-level) > 0. > sign*(gyroid(b)-level)
                assert dist(a, b) <= q["witness_width"] <= tol/256.
                assert max(dist(point, a), dist(point, b)) <= q["witness_distance"] <= tol
                assert native.query_trim_solid(owner, a, 0., solid)["state"] == "inside"
                assert native.query_trim_solid(owner, b, 0., solid)["state"] == "outside"
                boundaries += 1
    assert (len(roots_seen), boundaries, outside) == (24, 150, 606)
    print("Gap", level, len(roots_seen), boundaries, outside, flush=True)


def check_material(level, operation, owner):
    gap = (SOLIDS and abs(level) in (1.41422, 1.4143)
           and (level > 0) == (operation == "cut"))
    regions = {}
    checked = 0
    for point in product((1.25, 3.75, 5., 6.25, 8.75), repeat=3):
        value = gyroid(point)
        if abs(value-level) < 1.e-5:
            continue
        inside = (value < level) == (operation == "common")
        status = native.classify_trim(owner, point, 1.e-7)
        assert status == ("inside" if inside else "outside"), (level, operation, point, status)
        if SOLIDS:
            query = native.query_trim_solid(owner, point, 1.e-7)
            assert query["state"] == status and (query["region"] > 0) == inside
            if inside:
                assert native.query_trim_solid(owner, point, 1.e-7, query["region"])["state"] == status
                if gap:
                    # The eight extrema are strictly inside separate islands.
                    assert abs(abs(value)-1.5) < 1.e-13
                    regions[octant(point)] = query["region"]
        checked += 1
    assert checked > 80
    if gap:
        check_gap(level, owner, regions)
    return checked


def check_repeated_islands(box):
    # Two periods on every axis. There are 64 distinct material islands
    # in Cut, but their complementary walls all belong to one Common.
    level = 1.49
    field = native.gyroid(5., level, (0.,)*3, (10.,)*3)
    coarse, fine = (1000.*(1.-fraction(level, n)) for n in (768, 1536))
    assert abs(coarse-fine) < .001
    coords = [.625+1.25*j for j in range(8)]
    extrema = {p: gyroid(p, 5.) for p in product(coords, repeat=3)}
    extrema = {p: v for p, v in extrema.items() if abs(abs(v)-1.5) < 1.e-13}
    assert len(extrema) == 128
    for op, count, volume in (("cut", 64, fine), ("common", 1, 1000.-fine)):
        owner = native.native_body(box, field, op, volume_tolerance=.1)
        info = native.inspect_trim(owner)
        assert info["solid_validated"] and info["solid_count"] == count
        assert info["shell_count"] == (64 if op == "cut" else 65)
        assert sum(s["cavity"] for s in info["shells"]) == (0 if op == "cut" else 64)
        assert info["surface_bound"] <= .1
        assert info["volume_lower"] <= volume <= info["volume_upper"]
        assert info["volume_upper"]-info["volume_lower"] <= .1
        for region in info["solids"]:
            assert 0. < region["volume_lower"] <= volume/count <= region["volume_upper"]
        seen = set()
        for p, value in extrema.items():
            inside = (value > level) == (op == "cut")
            hit = native.query_trim_solid(owner, p, 1.e-5)
            assert hit["state"] == ("inside" if inside else "outside")
            assert (hit["region"] > 0) == inside
            if inside:
                seen.add(hit["region"])
            for i in range(1, count+1):
                selected = native.query_trim_solid(owner, p, 1.e-5, i)
                assert selected["state"] == ("inside" if i == hit["region"] else "outside")
                assert selected["region"] == (i if i == hit["region"] else 0)
        assert seen == set(range(1, count+1))
        print("Repeated", op, count, info["shell_count"], info["volume_lower"],
              volume, info["volume_upper"], info["surface_bound"], flush=True)


def exercise(box, level, operation):
    build = native.native_body if SOLIDS else native.native_trim
    field = native.gyroid(10., level, (0.,)*3, (10.,)*3)
    operands = (field, box) if operation == "common" else (box, field)
    if abs(level) in (1., sqrt(2.)):
        # A nontransverse box contact or unresolved interior saddle must
        # never be published as a regular result.
        try:
            build(*operands, operation)
        except RuntimeError as error:
            assert "nontransverse" in str(error), error
            print("Unresolved", level, operation, error, flush=True)
            return None
        raise AssertionError((level, operation, "accepted a singularity"))
    owner = build(*operands, operation)
    info = native.inspect_trim(owner)
    if SOLIDS:
        check_solids(level, operation, info)
        check_corner(level, operation, owner, info)
    assert 0. <= info["curve_bound"] <= info["surface_bound"] <= .1
    assert len(info["point_contacts"]) == (8 if abs(level) == 1.5 else 2 if not level else 0)
    if abs(level) >= 1.5:
        full = (level > 0) == (operation == "common")
        assert info["face_count"] == (6 if full else 0)
    else:
        assert 0 in info["sources"] and info["contact_pairs"] > 0
    roots, error = check_roots(box, level, owner, info)
    sites = check_material(level, operation, owner)
    print("Checked", level, operation, info["triangle_count"], info["surface_bound"],
          sites, roots, error, flush=True)
    return info["surface_bound"], sites, roots, error


def main():
    box = Part.makeBox(10., 10., 10.)
    levels = (0., .0001, .001, .01, .2, -.3, .51, .85, .999, .9999, -.9999,
              1., -1., 1.001, 1.26, 1.3, -1.3, 1.34, 1.4, 1.4142, -1.4142,
              1.41421, -1.41421, sqrt(2.), -sqrt(2.), 1.41422, -1.41422,
              1.4143, 1.42, -1.42, 1.45, 1.49, 1.5, -1.5, 1.51, -1.51)
    checked = []
    for level, operation in product(levels, ("common", "cut")):
        result = exercise(box, level, operation)
        if result is not None:
            checked.append(result)
    bounds, sites, roots, deviations = zip(*checked)
    assert len(checked) == 64
    if SOLIDS:
        check_repeated_islands(box)
    print("Native body sweep passed" if SOLIDS else "Native trim sweep passed",
          len(checked), 2*len(levels)-len(checked),
          max(bounds), sum(sites), sum(roots), max(deviations), flush=True)


try:
    main()
except BaseException:
    traceback.print_exc()
    os._exit(1)
