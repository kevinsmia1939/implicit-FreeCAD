# SPDX-License-Identifier: LGPL-2.1-or-later
"""Independent reference points for the 0.1 mm native gyroid examples.

Run with the matched FreeCADCmd. Solve trigonometric roots directly and measure
distance to the actual uploaded face triangles and edge segments. In reverse,
bracket roots on the original surfaces from interior display samples. The
kernel's bounds remain separate requirements.
"""
from collections import defaultdict
from math import asin, atan2, ceil, cos, dist, floor, hypot, pi, sin, sqrt, tau
import os
from random import Random
import traceback

import FreeCAD as App
import ImplicitOCCT as native
import Part


REPEATS = os.getenv("IMPLICIT_REFERENCE_REPEATS") == "1"
SOLIDS = REPEATS or os.getenv("IMPLICIT_REFERENCE_SOLIDS") == "1"


def build(tool, field, operation="common", **settings):
    owner = native.native_trim(tool, field, operation, build_solid=SOLIDS, **settings)
    if SOLIDS:
        info = native.inspect_trim(owner)
        assert info["solid_validated"] and info["face_witnesses"] == info["face_count"]
        assert info["solid_count"] == len(set(info["regions"]))
        assert info["shell_count"] == len(set(info["components"]))
        assert all(shell["closed"] for shell in info["shells"])
        assert info["maximum_tolerance"] <= info["tolerance"]
        assert info["volume_lower"] > 0.
        assert info["volume_upper"] - info["volume_lower"] <= info["volume_tolerance"]
    return owner


def roots(x, y, height, k, level):
    # With x and y fixed, solve r sin(k*z + phase) = target on the open
    # interval. Cyclic permutations use this same formula on the flat caps.
    a, b = cos(k*x), sin(k*y)
    radius = hypot(a, b)
    target = level - sin(k*x)*cos(k*y)
    if radius <= abs(target):
        return
    phase, alpha = atan2(b, a), asin(target/radius)
    for angle in (alpha - phase, pi - alpha - phase):
        start = angle % tau
        for period in range(ceil(height*k/tau)):
            z = (start + period*tau)/k
            if 1.e-9 < z < height - 1.e-9:
                yield z


def samples(size, count):
    # Avoid periodic roots exactly on grid or mask corners.
    for i in range(count):
        yield (i + .371)*size/count


def references(length, pitch, level, radius, bore):
    k = tau/pitch

    def inside(x, y):
        r = hypot(x - 5., y - 5.)
        return not radius or (r > radius if bore else r < radius)

    surface, curve = [], []
    for x in samples(length, 28):
        for y in samples(10., 29):
            if inside(x, y):
                surface.extend((x, y, z) for z in roots(x, y, 10., k, level))
    for z in (0., 10.):
        for y in samples(10., 97):
            curve.extend((x, y, z) for x in roots(y, z, length, k, level) if inside(x, y))
    if radius:
        for angle in samples(tau, 191):
            x, y = 5. + radius*cos(angle), 5. + radius*sin(angle)
            curve.extend((x, y, z) for z in roots(x, y, 10., k, level))
    if not radius or bore:
        for x in (0., length):
            for y in samples(10., 73):
                curve.extend((x, y, z) for z in roots(x, y, 10., k, level))
        for y in (0., 10.):
            for x in samples(length, 73):
                curve.extend((x, y, z) for z in roots(x, y, 10., k, level))
    return surface, curve


def segment_distance(p, a, b):
    v, w = b-a, p-a
    t = min(1., max(0., w.dot(v)/v.dot(v)))
    return (w-v*t).Length


def triangle_distance(p, a, b, c):
    n = (b-a).cross(c-a)
    if all(n.dot((v-u).cross(p-u)) >= 0. for u, v in ((a, b), (b, c), (c, a))):
        return abs(n.dot(p-a))/n.Length
    return min(segment_distance(p, u, v) for u, v in ((a, b), (b, c), (c, a)))


def reverse_witness(p, bound, length, pitch, level, radius, bore, edge):
    """Find a mathematical root near an uploaded centroid or segment midpoint.

    The other carrier walls must be at least one budget away. That guarantees
    the entire sign bracket stays on the retained patch, including at a bore.
    Multi-wall junctions have dedicated analytic tests in the kernel.
    """
    x, y, z = p
    walls = [(z, 2, 0.), (10. - z, 2, 10.)]
    if not radius or bore:
        walls.extend(((x, 0, 0.), (length-x, 0, length), (y, 1, 0.), (10.-y, 1, 10.)))
    if radius:
        radial = hypot(x-5., y-5.) - radius
        walls.append((radial if bore else -radial, 3, radius))
    walls.sort()
    assert walls[0][0] >= -bound, (p, walls)
    if walls[1 if edge else 0][0] <= bound:
        return None
    q, wall, offset = list(p), -1, 0.
    if edge:
        distance, wall, limit = walls[0]
        offset = abs(distance)
        assert offset < bound, (p, walls)
        if wall == 3:
            angle = atan2(y-5., x-5.)
            q[0], q[1] = 5.+radius*cos(angle), 5.+radius*sin(angle)
        else:
            q[wall] = limit

    k = tau/pitch
    a, b, c = (k*v for v in q)
    gradient = [cos(a)*cos(b)-sin(c)*sin(a), cos(b)*cos(c)-sin(a)*sin(b),
                cos(c)*cos(a)-sin(b)*sin(c)]
    if wall == 3:
        # A unit-speed helix stays on the exact outer cylinder or bore.
        tangent = -sin(angle)*gradient[0] + cos(angle)*gradient[1]
        speed = hypot(tangent, gradient[2])
        turn, rise = tangent/(speed*radius), gradient[2]/speed

        def path(t):
            phi = angle + turn*t
            return 5.+radius*cos(phi), 5.+radius*sin(phi), z+rise*t
    else:
        if wall >= 0:
            gradient[wall] = 0.
        norm = hypot(*gradient)
        u, v, w = (g/norm for g in gradient)

        def path(t):
            return q[0]+u*t, q[1]+v*t, q[2]+w*t

    def value(t):
        x, y, z = path(t)
        return sin(k*x)*cos(k*y) + sin(k*y)*cos(k*z) + sin(k*z)*cos(k*x) - level

    # Keep strict sign margins. The offset plus path length bounds the
    # distance to every point in the final bracket.
    hi = (bound - offset) * (1.-1.e-7)
    # A probe as long as the global budget can traverse two nearby
    # sheets, even though a shorter one crosses just the desired sheet.
    for _ in range(24):
        if value(-hi) < -1.e-12 and value(hi) > 1.e-12:
            break
        hi *= .5
    else:
        raise AssertionError((p, walls, bound))
    lo = -hi
    for _ in range(21):
        mid = .5*(lo+hi)
        sign = value(mid)
        if sign < -1.e-12:
            lo = mid
        elif sign > 1.e-12:
            hi = mid
        else:
            margin = min(.25*(hi-lo), 1.e-7)
            if value(mid-margin) < -1.e-12 and value(mid+margin) > 1.e-12:
                lo, hi = mid-margin, mid+margin
            break
    return offset + max(-lo, hi) + 1.e-10


def check_samples(samples_xyz, elements, bound, model=None, edge=False):
    # Index the reference balls. Every element within the budget must touch
    # at least one of the same bins. Use all candidates for a distance minimum.
    assert samples_xyz and 0. < bound <= .1
    bins = defaultdict(list)
    for i, (x, y, z) in enumerate(samples_xyz):
        for a in range(floor(4*(x-bound)), floor(4*(x+bound))+1):
            for b in range(floor(4*(y-bound)), floor(4*(y+bound))+1):
                for c in range(floor(4*(z-bound)), floor(4*(z+bound))+1):
                    bins[a, b, c].append(i)
    points = [App.Vector(*p) for p in samples_xyz]
    best = [float("inf")]*len(points)
    reverse_max = tested = total = 0
    for vertices in elements:
        xs, ys, zs = zip(*vertices)
        total += 1
        if model is not None:
            center = tuple(sum(axis)/len(vertices) for axis in (xs, ys, zs))
            distance = reverse_witness(center, bound, *model, edge)
            if distance is not None:
                reverse_max = max(reverse_max, distance)
                tested += 1
        candidates = set()
        for a in range(floor(4*min(xs)), floor(4*max(xs))+1):
            for b in range(floor(4*min(ys)), floor(4*max(ys))+1):
                for c in range(floor(4*min(zs)), floor(4*max(zs))+1):
                    candidates.update(bins.get((a, b, c), ()))
        if candidates:
            v = [App.Vector(*p) for p in vertices]
            distance = triangle_distance if len(v) == 3 else segment_distance
            for i in candidates:
                best[i] = min(best[i], distance(points[i], *v))
    maximum = max(best)
    assert maximum <= bound, (samples_xyz[best.index(maximum)], maximum, bound)
    if model is not None:
        assert tested > 0 and reverse_max <= bound, (model, edge, tested, total, reverse_max)
    return maximum, (tested, total, reverse_max)


def check_refinement(name, tool, field, initial):
    """A display refinement must preserve these models' native topology."""
    def topology(info):
        return (info["face_count"], info["edge_count"], info["vertex_count"],
                len(set(info["regions"])), len(set(info["components"])),
                sorted(info["sources"]), sum(info["chart_edges"]))

    previous = initial
    for tolerance in (.075, .05, .025):
        owner = build(tool, field, tolerance=tolerance)
        info = native.inspect_trim(owner)
        assert topology(info) == topology(initial)
        assert info["triangle_count"] > previous["triangle_count"]
        assert info["curve_bound"] <= info["surface_bound"] <= tolerance
        assert info["surface_bound"] < previous["surface_bound"]
        print("refined", name, tolerance, info["triangle_count"], info["surface_bound"],
              flush=True)
        previous = info


def check_normals(owner, info, mesh, points, pitch, bore, operation):
    """Compare indexed vertex normals with the original surface equations."""
    normals = mesh["normals"]
    k = tau / pitch
    orientation = 1 if operation == "common" else -1
    indexed = []
    for face, (coords, indices) in enumerate(mesh["faces"], 1):
        by_node = {}
        for node, index in zip(coords, indices, strict=True):
            if node != -1:
                assert by_node.setdefault(node, index) == index
        indexed.append(by_node)
        implicit = info["sources"][face - 1] == 0
        if not implicit and isinstance(native.trim_face(owner, face).Surface, Part.Plane):
            assert len({normals[i] for i in by_node.values()}) == 1
            continue
        for node, index in by_node.items():
            x, y, z = points[node]
            if implicit:
                x, y, z = k * x, k * y, k * z
                gradient = (cos(x) * cos(y) - sin(z) * sin(x),
                            cos(y) * cos(z) - sin(x) * sin(y),
                            cos(z) * cos(x) - sin(y) * sin(z))
                sign, variation = orientation, 2 * k
            else:
                gradient = (x - 5, y - 5, 0.)
                sign, variation = (-1 if bore else 1), 1.
            magnitude = hypot(*gradient)
            expected = tuple(sign * component / magnitude for component in gradient)
            # Normals are evaluated before positions are rounded for Coin.
            # Normalizing can amplify the gradient error by at most 2/|g|.
            limit = 2 * variation * info["upload_bound"] / magnitude + 1.e-12
            assert dist(normals[index], expected) <= limit
    for chain, (left, right), chart in zip(mesh["edges"], info["edge_faces"],
                                            info["chart_edges"], strict=True):
        for node in chain:
            a, b = indexed[left - 1][node], indexed[right - 1][node]
            if chart:
                assert dist(normals[a], normals[b]) < 1.e-12
            else:
                assert a != b and dist(normals[a], normals[b]) > 1.e-8


def face_triangles(mesh, points, faces):
    for face in faces:
        coords, _ = mesh["faces"][face-1]
        for i in range(0, len(coords), 4):
            yield points[coords[i]], points[coords[i+1]], points[coords[i+2]]


def check_repeats(count, pitch, level, operation):
    """Probe the uploaded coordinates in every period, including the compact layout."""
    side = count * pitch
    box = Part.makeBox(side, side, side)
    field = native.gyroid(pitch, level, (0.,) * 3, (side,) * 3)
    owner = build(box, field, operation)
    info = native.inspect_trim(owner)
    assert info["solid_validated"] and info["periodic_gyroid"]
    assert info["curve_bound"] <= info["surface_bound"] <= .1
    mesh = native.trim_display(owner)
    x, y, z = mesh["origin"]
    points = [(a+x, b+y, c+z) for a, b, c in mesh["points"]]
    check_normals(owner, info, mesh, points, pitch, False, operation)

    # The reference helpers use 10 mm transverse extents. Scale both
    # distances and tolerances uniformly, then report in model units.
    scale = 10. / side
    if scale != 1.:
        points = [tuple(coord * scale for coord in point) for point in points]
    period = pitch * scale
    k = tau / period
    rng = Random(107)
    surface, curve = [], []
    for i in range(count):
        for j in range(count):
            for m in range(count):
                # Vary section lines between periods. Include internal seams
                # and both roots of each transverse sinusoid.
                for _ in range(50):
                    x = (i + (0. if m % 4 == 0 else rng.random())) * period
                    y = (j + rng.random()) * period
                    zs = list(roots(x, y, period, k, level))
                    if zs:
                        surface.extend((x, y, z + m * period) for z in zs)
                        break
                else:
                    raise AssertionError((i, j, m, level))
            for wall in (0., 10.):
                t = (i + rng.random()) * period
                for root in roots(wall, t, period, k, level):
                    u = root + j * period
                    curve.extend(((wall, t, u), (u, wall, t), (t, u, wall)))

    is_field = [source == 0 for source in info["sources"]]
    triangles = face_triangles(mesh, points, (i for i, flag in enumerate(is_field, 1) if flag))
    segments = ((points[a], points[b])
                for chain, (left, right) in zip(mesh["edges"], info["edge_faces"], strict=True)
                if is_field[left-1] != is_field[right-1]
                for a, b in zip(chain, chain[1:]))
    model = 10., period, level, 0., False
    for kind, samples_xyz, elements in (("surface", surface, triangles), ("curve", curve, segments)):
        bound = info[kind + "_bound"]
        forward, (tested, total, reverse) = check_samples(
            samples_xyz, elements, bound * scale, model, kind == "curve")
        assert tested > total / 2
        print("repeats", count, pitch, level, operation, kind, "roots", len(samples_xyz),
              "reverse", tested, "of", total, "mm", forward / scale, reverse / scale,
              "bound", bound, flush=True)


def check_model(name, length, pitch, level, radius=0., bore=False):
    box = Part.makeBox(length, 10., 10.)
    if bore:
        tool = box.cut(Part.makeCylinder(radius, 12., App.Vector(5., 5., -1.)))
    elif radius:
        tool = Part.makeCylinder(radius, 10., App.Vector(5., 5., 0.))
    else:
        tool = box
    field = native.gyroid(pitch, level, (0.,)*3, (length, 10., 10.))
    surface, curve = references(length, pitch, level, radius, bore)
    for operation in ("common", "cut"):
        owner = build(tool, field, operation)
        info = native.inspect_trim(owner)
        mesh = native.trim_display(owner)
        x, y, z = mesh["origin"]
        points = [(a+x, b+y, c+z) for a, b, c in mesh["points"]]
        check_normals(owner, info, mesh, points, pitch, bore, operation)
        is_field = [source == 0 for source in info["sources"]]
        triangles = face_triangles(mesh, points, (i for i, field_face in enumerate(is_field, 1)
                                                  if field_face))
        segments = (
            (points[a], points[b])
            for chain, (left, right) in zip(mesh["edges"], info["edge_faces"])
            if is_field[left-1] != is_field[right-1]
            for a, b in zip(chain, chain[1:]))
        model = length, pitch, level, radius, bore
        face_max, face_reverse = check_samples(surface, triangles, info["surface_bound"], model)
        edge_max, edge_reverse = check_samples(curve, segments, info["curve_bound"], model, True)
        print("reverse", name, operation, *face_reverse, *edge_reverse, flush=True)
        if name == "cylinder":
            check_cylinder(owner, field, operation)
        if operation == "common" and name in ("default", "cylinder"):
            check_refinement(name, tool, field, info)
        print(name, operation, len(set(info["regions"])), info["face_count"], info["edge_count"],
              info["vertex_count"], info["triangle_count"], info["native_curve_bound"],
              info["upload_bound"], info["surface_bound"], len(surface), face_max,
              len(curve), edge_max, flush=True)


def check_cylinder(direct, field, operation):
    # Part::Cylinder extrudes a circular face. Part.makeCylinder uses the
    # primitive builder. The adaptive buffers can differ between these B-Reps.
    doc = App.newDocument("CylinderReference")
    obj = doc.addObject("Part::Cylinder", "Cylinder")
    obj.Placement = App.Placement(App.Vector(5., 5., 0.), App.Rotation())
    obj.Height, obj.Radius = 10., 3.
    doc.recompute()
    feature = build(obj.Shape, field, operation)
    for boundary in (direct, feature):
        info = native.inspect_trim(boundary)
        assert (info["face_count"], info["edge_count"], info["vertex_count"]) == (8, 18, 12)
        assert len(set(info["regions"])) == 1 and info["surface_bound"] <= .1
    def clearance(x, y, z):
        return min(3.-hypot(x-5., y-5.), z, 10.-z)

    check_signs((direct, feature), operation, 0., clearance, Random(427), (-1., 11.))
    App.closeDocument(doc.Name)


def gyroid(x, y, z, level, pitch=10.):
    k = tau/pitch
    return sin(k*x)*cos(k*y) + sin(k*y)*cos(k*z) + sin(k*z)*cos(k*x) - level


def check_signs(boundaries, operation, level, clearance, random, limits, pitch=10.):
    tested = inside_count = 0
    for _ in range(5000):
        x, y, z = (random.uniform(*limits) for _ in range(3))
        value = gyroid(x, y, z, level, pitch)
        margin = clearance(x, y, z)
        if min(abs(margin), abs(value)) <= 1.e-5:
            continue
        inside = margin > 0. and (value < 0.) == (operation == "common")
        for boundary in boundaries:
            if SOLIDS:
                probe = native.query_trim_solid(boundary, (x, y, z), 1.e-7)
                assert bool(probe["region"]) == inside and probe["distance_lower_bound"] > 1.e-7
                state = probe["state"]
            else:
                state = native.classify_trim(boundary, (x, y, z), 1.e-7)
            assert state == ("inside" if inside else "outside"), (state, x, y, z)
        tested += 1
        inside_count += inside
    assert tested >= 4900 and 0 < inside_count < tested
    return tested, inside_count


def physical_topology(info, mesh):
    """Compare equivalent carriers whose parameter seams cut different patches."""
    sources = info["sources"]
    groups = list(range(len(sources)))
    curves = defaultdict(lambda: defaultdict(list))
    for (a, b), (left, right), chart in zip(info["edge_vertices"], info["edge_faces"],
                                             info["chart_edges"], strict=True):
        i, j = left-1, right-1
        if chart:
            assert sources[i] == sources[j]
            old, new = groups[j], groups[i]
            groups = [new if group == old else group for group in groups]
        else:
            pair = tuple(sorted((sources[i], sources[j])))
            curves[pair][a].append(b)
            curves[pair][b].append(a)

    # A true curve can be split by an arbitrary longitude. Count connected
    # chains per support pair and omit degree-two subdivisions of each chain.
    chains = []
    for pair, graph in curves.items():
        remaining = set(graph)
        while remaining:
            pending = [remaining.pop()]
            ends = []
            while pending:
                neighbors = graph[pending.pop()]
                if len(neighbors) != 2:
                    ends.append(len(neighbors))
                for neighbor in neighbors:
                    if neighbor in remaining:
                        remaining.remove(neighbor)
                        pending.append(neighbor)
            chains.append((pair, tuple(sorted(ends))))
    # In a closed triangulation, 3F = 2E. Its Euler characteristic detects
    # handle changes independently of how the charts partition the faces.
    euler = len(mesh["points"]) - info["triangle_count"]//2
    return (len(set(info["regions"])), len(set(info["components"])), euler,
            sorted(sources[i] for i in set(groups)), sorted(chains))


def check_tilted():
    """Tilt the solid relative to a fixed field in two independent ways."""
    center, up = App.Vector(5., 5., 5.), App.Vector(0., 0., 1.)
    height = 6.
    cases = (((1., 2., 3.), 10., 0.), ((-.35, .72, -.65), 8.5, .173),
             ((-.8, -1., .04), 12., -.26), ((.235, -.8, 1.3), 7., .34))
    for case, (direction, pitch, level) in enumerate(cases):
        axis = App.Vector(*direction).normalize()
        base = center - axis*(height/2.)
        placement = App.Placement(base, App.Rotation(up, axis))
        field = native.gyroid(pitch, level, (0.,)*3, (10.,)*3)
        for bottom, top in ((2.65, 2.65), (2.65, 1.4), (1.6, 2.72)):
            def make(p, direction):
                if bottom == top:
                    return Part.makeCylinder(bottom, height, p, direction)
                return Part.makeCone(bottom, top, height, p, direction)

            def clearance(x, y, z):
                v = App.Vector(x, y, z) - base
                t = v.dot(axis)
                radius = (v - axis*t).Length
                slope = (top-bottom)/height
                return min(t, height-t, (bottom+slope*t-radius)/hypot(1., slope))

            direct, placed = make(base, axis), make(App.Vector(), up)
            placed.Placement = placement
            for operation in ("common", "cut"):
                owners, topology, raw = [], [], []
                for tool in (direct, placed):
                    before = native._carrier_record(native.trim_arguments(tool, field, operation)[1])
                    owner = build(tool, field, operation)
                    assert before == native._carrier_record(native.trim_arguments(tool, field, operation)[1])
                    info, mesh = native.inspect_trim(owner), native.trim_display(owner)
                    assert 0. < info["curve_bound"] <= info["surface_bound"] <= .1
                    topology.append(physical_topology(info, mesh))
                    raw.append((info["face_count"], info["edge_count"], info["vertex_count"]))
                    owners.append(owner)
                assert topology[0] == topology[1], (case, bottom, top, operation, topology)
                counts = check_signs(owners, operation, level, clearance, Random(165+case),
                                     (0., 10.), pitch)
                print("tilted", case, bottom, top, operation, *counts, int(raw[0] != raw[1]),
                      flush=True)


def curved_carriers():
    # Each margin is positive in the carrier and 1-Lipschitz. Normalizing
    # the sloping cone wall is important here. The minimum over all walls
    # is also 1-Lipschitz and vanishes on the carrier boundary.
    center, base, axis = App.Vector(5., 5., 5.), App.Vector(5., 5., 1.5), App.Vector(0, 0, 1)

    def ball(x, y, z):
        return 3.2-hypot(x-5., y-5., z-5.)

    def segment(x, y, z):
        return min(ball(x, y, z), 3.2/sqrt(2.)-abs(z-5.))

    def sector(x, y, z):
        return min(3.15-hypot(x-5., y-5.), 3.5-abs(z-5.), x-5., y-5.)

    def frustum(x, y, z):
        side = (3.15-.15*(z-1.5)-hypot(x-5., y-5.))/hypot(1., .15)
        return min(side, 3.5-abs(z-5.))

    def cone_sector(x, y, z):
        return min(frustum(x, y, 10.-z), x-5., y-5.)

    def plate(x, y, z):
        return min(4.-abs(x-5.), 4.-abs(y-5.), 3.5-abs(z-5.),
                   hypot(x-3., y-5.)-1., hypot(x-7., y-5.)-1.)

    # Each horizontal section of a curved wall is a circle or circular arc.
    # Supply its center X, radius function and sweep independently of OCCT.
    sphere_wall = [(5., lambda z: sqrt(max(0., 3.2**2 - (z - 5.)**2)), tau)]
    yield Part.makeSphere(3.2, center), ball, sphere_wall
    yield Part.makeSphere(3.2, center, axis, -45., 45.), segment, sphere_wall
    yield Part.makeCylinder(3.15, 7., base, axis, 90.), sector, [(5., lambda z: 3.15, pi/2)]
    yield Part.makeCone(3.15, 2.1, 7., base), frustum, [(5., lambda z: 3.15-.15*(z-1.5), tau)]
    yield (Part.makeCone(2.1, 3.15, 7., base, axis, 90.), cone_sector,
           [(5., lambda z: 2.1+.15*(z-1.5), pi/2)])
    blank = Part.makeBox(8., 8., 7., App.Vector(1., 1., 1.5))
    for x in (3., 7.):
        blank = blank.cut(Part.makeCylinder(1., 9., App.Vector(x, 5., .5)))
    yield blank, plate, [(x, lambda z: 1., tau) for x in (3., 7.)]


def section_samples(walls, clearance, level, operation):
    """Solve sign changes on analytic rings independently of the trim algorithm."""
    retained, crossings = [], []
    for cx, radius, sweep in walls:
        for z in samples(10., 49):
            r = radius(z)

            def at(angle):
                return cx + r*cos(angle), 5. + r*sin(angle), z

            if r <= 0. or clearance(*at(sweep/2)) < -1.e-10:
                continue  # Outside the finite height of this wall.
            previous = 0.
            start = gyroid(*at(previous), level)
            for i in range(1, 97):
                angle = sweep*i/96
                p = at(angle)
                assert abs(clearance(*p)) < 1.e-10
                value = gyroid(*p, level)
                if (value < 0.) == (operation == "common") and i < 96:
                    retained.append(p)
                if start*value < 0.:
                    lo, hi = previous, angle
                    for _ in range(42):
                        mid = (lo + hi)/2
                        if (gyroid(*at(mid), level) < 0.) == (start < 0.):
                            lo = mid
                        else:
                            hi = mid
                    assert r*(hi-lo) < 1.e-12
                    crossings.append(at((lo + hi)/2))
                previous, start = angle, value
    return retained, crossings


def check_wall_distances(owner, info, mesh, points, wall_samples, intersections):
    """Only matching curved faces and their field edges can satisfy these probes."""
    field = {i for i, source in enumerate(info["sources"], 1) if not source}
    walls = {
        i for i, source in enumerate(info["sources"], 1)
        if source and not isinstance(native.trim_face(owner, i).Surface, Part.Plane)
    }
    seams = [i for i, pair in enumerate(info["edge_faces"])
             if field.intersection(pair) and walls.intersection(pair)]
    triangles = face_triangles(mesh, points, walls)
    uploaded = ((points[a], points[b]) for i in seams
                for a, b in zip(mesh["edges"][i], mesh["edges"][i][1:]))

    def native_segments():
        for i in seams:
            curve = native.trim_edge(owner, i+1).Curve
            assert curve.Degree == 1
            poles = [tuple(p) for p in curve.getPoles()]
            yield from zip(poles, poles[1:])

    face_max, _ = check_samples(wall_samples, triangles, info["surface_bound"])
    edge_max, _ = check_samples(intersections, uploaded, info["curve_bound"])
    native_max, _ = check_samples(intersections, native_segments(), info["native_curve_bound"])
    return len(wall_samples), face_max, len(intersections), edge_max, native_max


def check_carriers():
    level = .173
    field = native.gyroid(10., level, (0.,)*3, (10.,)*3)
    for tool, clearance, walls in curved_carriers():
        for operation in ("common", "cut"):
            owner = build(tool, field, operation)
            info = native.inspect_trim(owner)
            counts = check_signs((owner,), operation, level, clearance, Random(938), (0., 10.))
            mesh = native.trim_display(owner)
            origin = mesh["origin"]
            points = [tuple(a+b for a, b in zip(origin, xyz)) for xyz in mesh["points"]]
            nodes = {j for source, (indices, _) in zip(info["sources"], mesh["faces"])
                     if source for j in indices if j >= 0}
            # A necessary independent check at every uploaded carrier node.
            maximum = max(abs(clearance(*points[j])) for j in nodes)
            assert maximum <= info["surface_bound"] <= .1
            print("carrier", clearance.__name__, operation, *counts, len(nodes), maximum,
                  info["surface_bound"], flush=True)
            probes = section_samples(walls, clearance, level, operation)
            distances = check_wall_distances(owner, info, mesh, points, *probes)
            print("sections", clearance.__name__, operation, *distances, flush=True)


def check_examples():
    print("model op R F E V triangles native_curve upload surface samples max_face roots max_edge",
          flush=True)
    check_model("default", 10., 10., 0.)
    check_model("edited", 9., 11., .21)
    check_model("cylinder", 10., 10., 0., 3.)
    check_model("drilled", 10., 10., 0., 1.75, True)
    check_model("two-period", 10., 5., 0.)
    check_carriers()
    check_tilted()
    print("Native solid reference checks passed" if SOLIDS else "Native trim reference checks passed",
          flush=True)


try:
    if REPEATS:
        check_repeats(10, 1., 0., "common")
        check_repeats(10, 10., 0., "cut")
        check_repeats(5, 2., .23, "common")
        for operation in ("common", "cut"):
            check_repeats(20, .5, 0., operation)
            check_repeats(20, 1., 0., operation)
        print("Native repeated gyroid reference checks passed", flush=True)
    else:
        check_examples()
except BaseException:
    traceback.print_exc()
    os._exit(1)
