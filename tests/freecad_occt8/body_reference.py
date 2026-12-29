# SPDX-License-Identifier: LGPL-2.1-or-later
"""Independent volume, region and boundary checks under the OCCT 8 FreeCADCmd.

Integrate the exact retained length in z with two midpoint grids in x and y.
Use analytic columns of the original stock rather than its tessellation or
the kernel's support functions. Grid agreement is a numerical cross-check,
separate from the interval required of the native builder. For two
intersecting spheres compare with exact cap volumes and a circular seam.
"""
from math import acos, atan2, cos, dist, floor, fsum, hypot, pi, sin, sqrt, tau
import os
from random import Random
import traceback

import FreeCAD as App
import ImplicitOCCT as native
import Part


def length(x, y, low, high, k, level):
    # At fixed x,y retain cos(k*z - phase) <= (level - sin(k*x)*cos(k*y))/r.
    a, b = cos(k*x), sin(k*y)
    r = hypot(a, b)
    target = level - sin(k*x)*cos(k*y)
    if target >= r:
        return high - low
    if target <= -r:
        return 0.
    phase, theta = atan2(a, b), acos(target/r)

    def integral(z):
        u = k*z - phase
        periods = floor(u/tau)
        arc = min(tau - theta, u - periods*tau) - theta
        return periods*(tau - 2*theta) + max(0., arc)

    return (integral(high) - integral(low))/k


def rectangle(x0, y0, width, depth, low, high):
    def columns(n):
        for i in range(n):
            x = x0 + (i+.5)*width/n
            for j in range(n):
                yield x, y0 + (j+.5)*depth/n, low, high
    return width*depth, columns


def disc(x0, radius, ends, sweep=tau, sign=1):
    def columns(n):
        directions = [(cos((i+.5)*sweep/n), sin((i+.5)*sweep/n)) for i in range(n)]
        for j in range(n):
            # Uniform steps in radius squared give equal-area columns.
            r = radius*sqrt((j+.5)/n)
            low, high = ends(r)
            for u, v in directions:
                yield x0 + u*r, 5. + v*r, low, high
    return sign*.5*sweep*radius**2, columns


def integrate(parts, pitch, level, n):
    k = tau/pitch
    vol, common = [], []
    for area, columns in parts:
        total = retained = 0.
        for x, y, low, high in columns(n):
            retained += length(x, y, low, high, k, level)
            total += high-low
        vol.append(area*total/n**2)
        common.append(area*retained/n**2)
    return fsum(vol), fsum(common)


def models():
    center = App.Vector(5., 5., 5.)
    base = App.Vector(5., 5., 1.5)
    up = App.Vector(0, 0, 1)
    for name, dx, pitch, level in (("default", 10., 10., 0.), ("edited", 9., 11., .21),
                                   ("two-period", 10., 5., 0.)):
        yield (name, Part.makeBox(dx, 10., 10.), [rectangle(0., 0., dx, 10., 0., 10.)],
               100.*dx, pitch, level)

    cylinder = Part.makeCylinder(3., 10., App.Vector(5., 5., 0.))
    yield "cylinder", cylinder, [disc(5., 3., lambda r: (0., 10.))], 90.*pi, 10., 0.

    for second in (1., .85):
        stock = Part.makeBox(8., 8., 7., App.Vector(1., 1., 1.5))
        parts = [rectangle(1., 1., 8., 8., 1.5, 8.5)]
        for x, radius in ((3., 1.), (7., second)):
            stock = stock.cut(Part.makeCylinder(radius, 9., App.Vector(x, 5., .5)))
            parts.append(disc(x, radius, lambda r: (1.5, 8.5), sign=-1))
        yield ("plate-" + str(second), stock, parts, 7.*(64.-pi*(1.+second**2)), 10., .173)

    for angle in (90., 45.):
        h = 3.2*sin(angle*pi/180.)

        def ends(r, cap=h):
            half = min(cap, sqrt(3.2**2-r*r))
            return 5.-half, 5.+half

        volume = 2*pi*h*(3.2**2 - h*h/3.)
        stock = Part.makeSphere(3.2, center, up, -angle, angle)
        yield "sphere-" + str(angle), stock, [disc(5., 3.2, ends)], volume, 10., .173

    sector = Part.makeCylinder(3.15, 7., base, up, 90.)
    yield ("sector", sector, [disc(5., 3.15, lambda r: (1.5, 8.5), pi/2.)],
           7.*pi*3.15**2/4., 10., .173)
    volume = 7.*pi*(3.15**2 + 3.15*2.1 + 2.1**2)/3.
    cone = Part.makeCone(3.15, 2.1, 7., base)
    parts = [disc(5., 3.15, lambda r: (1.5, 1.5+min(7., (3.15-r)/.15)))]
    yield "frustum", cone, parts, volume, 10., .173
    cone = Part.makeCone(2.1, 3.15, 7., base, up, 90.)
    parts = [disc(5., 3.15, lambda r: (1.5+max(0., (r-2.1)/.15), 8.5), pi/2.)]
    yield "frustum-sector", cone, parts, volume/4., 10., .173


def probes(tool, parts, pitch, level, owners):
    # For every test column sample a strict point on one side, then
    # cut the column analytically. Check exact roots against both signs.
    k = tau/pitch
    rng = Random(637)
    count = roots = holes = 0

    def value(x, y, z):
        return sin(k*x)*cos(k*y) + sin(k*y)*cos(k*z) + sin(k*z)*cos(k*x) - level

    for area, columns in parts:
        for x, y, low, high in columns(19):
            z = rng.uniform(low, high)
            p = (x, y, z)
            if not tool.isInside(App.Vector(*p), 1.e-8, False):
                # Negative-weight columns run through the plate bores.
                holes += 1
                for owner, _ in owners:
                    q = native.query_trim_solid(owner, p, 1.e-8)
                    assert q["state"] == "outside" and not q["region"], q
                continue
            assert area > 0.
            f = value(*p)
            if abs(f) <= 1.e-6:
                continue
            count += 1
            for owner, info in owners:
                q = native.query_trim_solid(owner, p, 1.e-8)
                common = info["operation"] == "common"
                inside = (f < 0.) == common
                assert q["state"] == ("inside" if inside else "outside"), (q, p, f)
                assert q["distance_lower_bound"] > 1.e-8
                assert 0 <= q["region"] <= info["solid_count"] and bool(q["region"]) == inside
                for j in range(1, info["solid_count"]+1):
                    selected = native.query_trim_solid(owner, p, 1.e-8, j)
                    assert selected["state"] == ("inside" if q["region"] == j else "outside")
            a, b = cos(k*x), sin(k*y)
            target = level - sin(k*x)*cos(k*y)
            if abs(target) >= .999*hypot(a, b):
                continue
            theta, phase = acos(target/hypot(a, b)), atan2(a, b)
            for sign in (-1, 1):
                u = phase + sign*theta
                z0 = (u + (floor((k*low-u)/tau)+1)*tau)/k
                if not low+.001 < z0 < high-.001:
                    continue
                root = (x, y, z0)
                assert abs(value(*root)) <= 1.e-12
                roots += 1
                for owner, info in owners:
                    q = native.query_trim_solid(owner, root, .0001)
                    assert q["state"] == "boundary" and 0 < q["region"] <= info["solid_count"], (q, root)
                    assert q["witness_distance"] <= .0001 and q["witness_width"] <= .0001/256.
                    assert dist(q["inside"], q["outside"]) <= q["witness_width"]
                    assert native.query_trim_solid(owner, root, .0001, q["region"]) == q
                    for side in ("inside", "outside"):
                        point = q[side]
                        assert dist(root, point) <= q["witness_distance"]
                        assert (value(*point) < 0.) == ((side == "inside") == (info["operation"] == "common"))
                        assert native.query_trim_solid(owner, point, 0., q["region"])["state"] == side
    assert count > 250 and roots > 30, (count, roots)
    assert (holes >= 722) == (len(parts) > 1)
    return count, roots, holes


def corner_integral(owner, info, total, pitch, level):
    # The edited box has a small piece at the origin. On [0,0.5]^3
    # the partial derivatives are positive, and the level is exceeded
    # everywhere on x, y or z = 0.5. Integrate that piece separately.
    assert info["solid_count"] == 2
    assert tau*.5/pitch < pi/4. and sin(tau*.5/pitch) > level > 0.
    part = [rectangle(0., 0., .5, .5, 0., .5)]
    coarse, fine = (integrate(part, pitch, level, n)[1] for n in (144, 432))
    assert 0. < fine < .01 and abs(fine-coarse) < 1.e-6
    hit = native.query_trim_solid(owner, (.01,)*3, .001)
    assert hit["state"] == "inside" and hit["region"] in (1, 2)
    for index, region in enumerate(info["solids"], 1):
        reference = fine if index == hit["region"] else total-fine
        lo, hi = region["volume_lower"], region["volume_upper"]
        assert 0. < lo <= reference <= hi, (index, lo, reference, hi)
        print("Edited region", index, lo, reference, hi, flush=True)


def check(name, stock, parts, volume, pitch, level):
    tool, = stock.Solids
    assert abs(tool.Volume-volume) <= 1.e-7*volume
    coarse, fine = (integrate(parts, pitch, level, n) for n in (144, 432))
    assert abs(volume-fine[0]) <= .01, (name, volume, fine)
    discrepancy = abs(coarse[1] - fine[1])
    assert discrepancy < .1, (name, coarse, fine)
    field = native.gyroid(pitch, level, (0.,)*3, (10.,)*3)
    owners = []
    for operation in ("common", "cut"):
        reference = fine[1] if operation == "common" else volume-fine[1]
        owner = native.native_body(stock, field, operation)
        info = native.inspect_trim(owner)
        lo, hi = info["volume_lower"], info["volume_upper"]
        assert info["solid_validated"] and 0. < lo <= reference <= hi, (name, operation, lo, reference, hi)
        assert discrepancy < .05 * (hi-lo) and hi-lo <= info["volume_tolerance"]
        assert info["surface_bound"] <= .1
        if name == "edited" and operation == "common":
            corner_integral(owner, info, reference, pitch, level)
        owners.append((owner, info))
        print("Integral", name, operation, info["solid_count"], info["shell_count"], lo, reference, hi,
              discrepancy, info["surface_bound"], info["volume_cells"], flush=True)
    assert sum(i["volume_lower"] for _, i in owners) <= volume <= sum(i["volume_upper"] for _, i in owners)
    result = probes(tool, parts, pitch, level, owners)
    print("Probes", name, *result, flush=True)
    if name in ("default", "cylinder"):
        # Tighten only the bulk tolerance. Every uploaded coordinate,
        # seam and normal must stay fixed.
        owner, info = owners[0]
        width = info["volume_tolerance"]*.1
        tighter = native.native_body(stock, field, volume_tolerance=width)
        bounds = native.inspect_trim(tighter)
        lo, hi = bounds["volume_lower"], bounds["volume_upper"]
        assert info["volume_lower"] < lo <= volume/2. <= hi < info["volume_upper"]
        assert hi-lo <= width and bounds["volume_cells"] > info["volume_cells"]
        assert native.trim_display(owner) == native.trim_display(tighter)
        print("Tighter", name, lo, hi, bounds["volume_cells"], flush=True)


def sphere_lens(stock_radius, radius, separation, direction):
    # A conventional sphere and an implicit one meet on a circle. Their
    # intersection consists of the two caps on either side of its plane.
    def cap(r, h):
        return pi*h*h*(r-h/3.)

    def segment_distance(p, a, b):
        v = b-a
        t = min(1., max(0., (p-a).dot(v)/v.dot(v)))
        return (p-a-v*t).Length

    center = App.Vector(.25, -.75, 1.125)
    axis = App.Vector(*direction).normalize()
    base = App.Vector(0, 0, 1) if abs(axis.z) < .7 else App.Vector(1, 0, 0)
    u = axis.cross(base).normalize()
    v = axis.cross(u).normalize()
    other = center + axis*separation
    offset = (stock_radius**2-radius**2+separation**2)/(2.*separation)
    rho = sqrt(stock_radius**2-offset**2)
    middle = center + axis*offset
    common = cap(stock_radius, stock_radius-offset) + cap(radius, radius-separation+offset)
    stock = Part.makeSphere(stock_radius, center)
    field = native.bounded_sphere(tuple(other), radius, (-20.,)*3, (20.,)*3)
    before = stock.exportBrepToString()
    circle = [middle+rho*(u*cos(tau*j/72)+v*sin(tau*j/72)) for j in range(72)]
    for p in circle:
        assert abs((p-center).Length-stock_radius) < 1.e-11
        assert abs((p-other).Length-radius) < 1.e-11

    def compare_circle(spans, bound):
        assert spans
        to_seam = max(min(segment_distance(p, a, b) for a, b in spans) for p in circle)
        to_circle = 0.
        for a, b in spans:
            for p in (a, .5*(a+b)):
                w = p-middle
                h = w.dot(axis)
                to_circle = max(to_circle, hypot(h, (w-axis*h).Length-rho))
        assert max(to_seam, to_circle) <= bound, (to_seam, to_circle, bound)
        return to_seam, to_circle

    def check_seam(owner, info, operation):
        # The B-Rep may split the circle at a chart seam. Check the
        # physical chain across every chart and every placed spline pole.
        mesh = native.trim_display(owner)
        origin = App.Vector(*mesh["origin"])
        native_spans, spans = [], []
        for i, chain in enumerate(mesh["edges"]):
            if info["chart_edges"][i]:
                continue
            left, right = info["edge_faces"][i]
            assert {info["sources"][left-1], info["sources"][right-1]} == {0, 1}
            curve = native.trim_edge(owner, i+1).Curve
            assert curve.Degree == 1
            points = [origin+App.Vector(*mesh["points"][j]) for j in chain]
            poles = curve.getPoles()
            native_spans.extend(zip(poles, poles[1:]))
            for pole, actual in zip(poles, points, strict=True):
                assert (pole-actual).Length <= info["upload_bound"]
            spans.extend(zip(points, points[1:]))
        for point in circle:
            hit = native.query_trim_solid(owner, tuple(point), .001, 1)
            assert hit["state"] == "boundary" and hit["region"] == 1, hit
            for side in ("inside", "outside"):
                p = App.Vector(*hit[side])
                field_value = (p-other).Length-radius
                signed = max((p-center).Length-stock_radius,
                             field_value if operation == "common" else -field_value)
                assert signed < 0. if side == "inside" else signed > 0.
        raw = compare_circle(native_spans, info["native_curve_bound"])
        displayed = compare_circle(spans, info["curve_bound"])
        return len(spans), *raw, *displayed

    for tolerance in (.1, .05):
        for operation in ("common", "cut"):
            operands = (field, stock) if operation == "common" else (stock, field)
            exact = common if operation == "common" else 4.*pi*stock_radius**3/3.-common
            owner = native.native_body(*operands, operation, tolerance=tolerance,
                                       volume_tolerance=.03*stock_radius**3)
            info = native.inspect_trim(owner)
            assert info["solid_validated"] and info["solid_count"] == info["shell_count"] == 1
            assert info["shells"][0]["euler"] == 2 and info["shells"][0]["closed"]
            assert info["volume_lower"] <= exact <= info["volume_upper"]
            assert info["solids"][0]["volume_lower"] <= exact <= info["solids"][0]["volume_upper"]
            assert info["volume_upper"] - info["volume_lower"] <= info["volume_tolerance"]
            assert info["curve_bound"] <= info["surface_bound"] <= tolerance
            samples = check_seam(owner, info, operation)
            assert stock.exportBrepToString() == before
            print("Lens", stock_radius, radius, separation, operation, tolerance,
                  info["volume_lower"], exact, info["volume_upper"], *samples,
                  info["surface_bound"], flush=True)


def check_spheres():
    for case in ((3., 2., 2., (1, 0, 0)), (2., 2., 2.2, (2, 3, 5)),
                 (2., 3., 1.5, (-7, 1, 3)), (4., 1., 4.75, (-1, -1, 2)),
                 (2.5, 2.5, 3.6, (.25, 2., -.3)), (3., 2., 1.15, (1, 0, 0))):
        sphere_lens(*case)


try:
    for model in models():
        check(*model)
    check_spheres()
    print("Native body integrals passed", flush=True)
except BaseException:
    traceback.print_exc()
    os._exit(1)
