# SPDX-License-Identifier: LGPL-2.1-or-later
"""Manual stress checks for rectangular repeats and cancellation in real workers.

Run with the matched FreeCADCmd. Run on an idle host to observe short worker
phases. This deliberately reports a missed phase rather than counting a later
cancellation as coverage.
"""
from math import cos, prod, sin, tau
import os
from random import Random
import time
import traceback

import FreeCAD as App
import ImplicitOCCT as native
import Part


# Periods per axis, pitch and level. Exercise transitions to the compact
# construction, long thin specimens, offset boxes and isolated components.
CASES = (
    ((20, 20, 20), .5, 0.), ((24, 16, 20), .5, 0.),
    ((17, 19, 23), .5, 0.), ((19, 20, 20), .5, 0.),
    ((10, 12, 8), 10., 0.), ((6, 11, 14), 10., 0.),
    ((3, 2, 128), 2., 0.), ((1, 1, 128), 1., 0.),
    ((5, 2, 6), 2., .23), ((5, 2, 6), 2., -.23),
    ((3, 2, 4), 2., .8), ((3, 2, 4), 2., -.8),
    ((5, 2, 6), 2., 1.49), ((5, 2, 6), 2., -1.49),
    ((3, 3, 2), 1., 1.42), ((3, 3, 2), 1., -1.42),
    ((20, 20, 20), 1., 0.), ((24, 16, 20), 1., 0.),
)
LIMITS = (
    ((4, 3, 2), 1., 1.42), ((4, 3, 2), 1., -1.42),
    ((20, 20, 20), 2., 0.), ((21, 21, 21), .5, 0.),
)


def check_solid(counts, pitch, level, shift, operation):
    sizes = tuple(n * pitch for n in counts)
    low = tuple((offset - n) * pitch / 2. for offset, n in zip(shift, counts))
    high = tuple(a + d for a, d in zip(low, sizes))
    box = Part.makeBox(*sizes, App.Vector(*low))
    field = native.gyroid(pitch, level, low, high, .1)
    owner = native.native_body(box, field, operation, tolerance=.1)
    info = native.inspect_trim(owner)
    assert info["periodic_gyroid"] and info["solid_validated"]
    assert 0. < info["surface_bound"] <= .1 and info["triangle_count"] <= 600000
    assert info["contact_pairs"] > 0 and info["native_contact_pairs"] > 0
    lower, upper = info["volume_lower"], info["volume_upper"]
    assert 0. < lower <= upper and upper - lower <= info["volume_tolerance"]
    if level == 0.:
        assert info["solid_count"] == 1 and lower <= prod(sizes) / 2. <= upper
        assert info["face_count"] == 4 * sum(counts) + 1
        assert info["edge_count"] == 12 * sum(counts) - 6
        assert info["vertex_count"] == 8 * sum(counts) - 5

    rng = Random(137)
    checked = 0
    for _ in range(330):
        q = tuple(a + .001 + (d - .002) * rng.random() for a, d in zip(low, sizes))
        x, y, z = (tau * a / pitch for a in q)
        f = sin(x) * cos(y) + sin(y) * cos(z) + sin(z) * cos(x) - level
        if abs(f) < 1.e-4:
            continue
        state = native.query_trim_solid(owner, q, 1.e-7)["state"]
        expected = "inside" if (f < 0.) == (operation == "common") else "outside"
        assert state == expected, (counts, pitch, level, shift, operation, q, state, f)
        checked += 1
    assert checked > 325
    print("Checked", counts, pitch, level, shift, operation, checked, flush=True)
    return lower, upper, checked


def check_worker(operation, target=None, occurrence=1):
    box = Part.makeBox(10., 10., 10.)
    field = native.gyroid(.5, 0., (0.,) * 3, (10.,) * 3, .1)
    job = native.start_trim_job(box, field, operation, build_solid=True, tolerance=.1)
    deadline = time.monotonic() + 120.
    phases = []
    requested = False
    while True:
        status = native.native_job_status(job)
        state, phase = status["state"], status["phase"]
        if state not in ("running", "queued", "cancelling"):
            break
        if not phases or phase != phases[-1]:
            phases.append(phase)
        if target and not requested and phase == target and phases.count(target) == occurrence:
            native.cancel_native_job(job)
            requested = True
        if time.monotonic() > deadline:
            native.cancel_native_job(job)
            raise TimeoutError(status)
        time.sleep(.00025)
    if target:
        assert requested and state == "cancelled", (target, occurrence, phases, status)
        try:
            native.take_trim_job(job)
        except RuntimeError:
            print("Cancelled", operation, target, occurrence, flush=True)
            return
        raise AssertionError("Cancelled worker exposed a partial result")
    assert state == "ready", status
    info = native.inspect_trim(native.take_trim_job(job))
    assert info["solid_validated"] and info["solid_count"] == 1
    assert info["triangle_count"] == 584808 and info["periodic_gyroid"]
    assert info["volume_lower"] <= 500. <= info["volume_upper"]
    assert 0. < info["surface_bound"] <= .1
    print("Recovered", operation, info["contact_pairs"], info["native_contact_pairs"], flush=True)


def main():
    sites = 0
    for i, (counts, pitch, level) in enumerate(CASES):
        shift = ((i + 1) % 2, 1 - (i // 2) % 2, i % 3 - 1)
        lo, hi, n = check_solid(counts, pitch, level, shift, "common")
        cut_lo, cut_hi, m = check_solid(counts, pitch, level, shift, "cut")
        assert lo + cut_lo <= prod(counts) * pitch**3 <= hi + cut_hi
        sites += n + m
    for operation in ("common", "cut"):
        for case in LIMITS:
            try:
                check_solid(*case, (0, 1, -1), operation)
            except RuntimeError as error:
                if "(triangle_budget)" not in str(error):
                    raise
                print("Limit", case, operation, flush=True)
            else:
                raise AssertionError(("Recheck documented work limits", case, operation))
        for phase in ("topology", "trim_attachment", "geometry", "meshing",
                      "shell_assembly", "contact_audit", "coverage"):
            check_worker(operation, phase)
        check_worker(operation, "contact_audit", 2)
        check_worker(operation)
    print("Native repeat stress checks passed", 2 * len(CASES), "builds", sites, "sites", flush=True)


try:
    main()
except BaseException:
    traceback.print_exc()
    os._exit(1)
