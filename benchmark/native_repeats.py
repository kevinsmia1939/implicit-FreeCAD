# SPDX-License-Identifier: LGPL-2.1-or-later
"""Time fresh field-backed gyroids in the matched FreeCADCmd.

Set IMPLICIT_CSV for a clean CSV file and IMPLICIT_RUNS for the sample count.
IMPLICIT_CASES accepts comma-separated case names. IMPLICIT_BASELINE=1 allows
the unoptimized kernel to report budget failures on the same inputs.
IMPLICIT_PROFILE=1 samples one worker job per case instead of timing medians.
"""
import csv
import gc
import os
from statistics import median
import sys
import time
import traceback

import FreeCAD
import Implicit
import ImplicitOCCT as native
import Part


# Name, periods on each axis, pitch (mm), gyroid level, operation, solid.
CASES = (
    ("single-boundary", 1, 10., 0., "common", False),
    ("single-solid", 1, 10., 0., "common", True),
    ("eight-boundary", 2, 5., 0., "common", False),
    ("eight-solid", 2, 5., 0., "common", True),
    ("eight-large", 2, 10., 0., "common", True),
    ("twenty-seven", 3, 10., 0., "common", True),
    ("one-twenty-five", 5, 2., 0., "common", True),
    ("thousand-boundary", 10, 1., 0., "common", False),
    ("thousand-solid", 10, 1., 0., "common", True),
    ("thousand-large", 10, 10., 0., "common", True),
    ("thousand-cut", 10, 10., 0., "cut", True),
    ("small-pitch", 18, 1., 0., "common", True),
    ("level-eight", 2, 5., .23, "common", True),
    ("level-large", 5, 2., .23, "common", True),
    ("islands", 2, 5., 1.49, "cut", True),
    ("islands-large", 5, 2., 1.49, "cut", True),
    ("cavities-large", 5, 2., 1.49, "common", True),
    ("eight-thousand", 20, .5, 0., "common", True),
    ("eight-thousand-cut", 20, .5, 0., "cut", True),
    ("eight-thousand-large", 20, 1., 0., "common", True),
    ("eight-thousand-large-cut", 20, 1., 0., "cut", True),
    ("over-budget", 21, .5, 0., "common", True),
)


def sample_worker(box, field, operation, solid, start, phases):
    """Keep the two contact passes separate and exclude polling from normal timings."""
    job = native.start_trim_job(box, field, operation, tolerance=.1, build_solid=solid)
    previous, since = "prepare", start
    while True:
        status = native.native_job_status(job)
        now = time.perf_counter()
        active = status["state"] in ("queued", "running", "cancelling")
        phase = status["phase"] if active else None
        if phase != previous:
            phases.append((previous, 1000. * (since - start), 1000. * (now - since)))
            previous, since = phase, now
        if not active:
            if status["state"] != "ready":
                raise RuntimeError(status["error"] or status["state"])
            return native.take_trim_job(job)
        if now - start > 240.:
            native.cancel_native_job(job)
            raise TimeoutError(status)
        time.sleep(.005)


def measure(case, baseline, phases=None):
    name, count, pitch, level, operation, solid = case
    side = count * pitch
    gc.collect()
    start = time.perf_counter()
    try:
        box = Part.makeBox(side, side, side)
        field = native.gyroid(pitch, level, (0.,) * 3, (side,) * 3, .1)
        if phases is None:
            owner = native.native_trim(box, field, operation, tolerance=.1, build_solid=solid)
        else:
            owner = sample_worker(box, field, operation, solid, start, phases)
    except RuntimeError as error:
        elapsed = time.perf_counter() - start
        # Reject unexpected failures even when collecting the old baseline.
        reasons = ("cell_budget", "triangle_budget", "body_volume_budget")
        reason = next((r for r in reasons if f"({r})" in str(error)), None)
        if not reason or not (baseline or (name == "over-budget" and reason == "triangle_budget")):
            raise
        return elapsed, (reason,) + ("",) * 9
    elapsed = time.perf_counter() - start
    info = native.inspect_trim(owner)
    if not baseline:
        assert info["periodic_gyroid"]
        assert name != "over-budget", "Recheck the documented triangle limit"
    assert 0. < info["surface_bound"] <= .1
    assert 0. < info["curve_bound"] <= .1
    assert 0 < info["triangle_count"] <= 600000 and 0 < info["cells"] <= 4000000
    assert info["contact_pairs"] > 0 and info["solid_validated"] == solid
    if not level:
        assert info["sources"].count(0) == 1
        assert (info["face_count"], info["edge_count"], info["vertex_count"]) == (
            12 * count + 1, 36 * count - 6, 24 * count - 5)
    if solid:
        lo, hi = info["volume_lower"], info["volume_upper"]
        assert 0. < lo <= hi and hi - lo <= info["volume_tolerance"]
        if not level:
            assert info["solid_count"] == 1 and lo <= side ** 3 / 2. <= hi
        elif level == .23:
            assert info["solid_count"] == 2
        else:
            assert info["solid_count"] == (8 * count ** 3 if operation == "cut" else 1)
            assert info["shell_count"] == 8 * count ** 3 + int(operation == "common")
    return elapsed, (
        "ok", info["cells"], info["triangle_count"], info["face_count"], info["edge_count"],
        info["vertex_count"], info["solid_count"], info.get("volume_cells", ""),
        f'{info["surface_bound"]:.12g}', info["contact_tests"],
    )


def run(stream):
    repeats = int(os.getenv("IMPLICIT_RUNS", "3"))
    if repeats < 1:
        raise ValueError("IMPLICIT_RUNS must be positive")
    baseline = os.getenv("IMPLICIT_BASELINE") == "1"
    selected = set(filter(None, os.getenv("IMPLICIT_CASES", "").split(",")))
    if selected - {c[0] for c in CASES}:
        raise ValueError("Unknown IMPLICIT_CASES entry")
    writer = csv.writer(stream, lineterminator="\n")
    revision = "before" if baseline else "after"
    if os.getenv("IMPLICIT_PROFILE") == "1":
        if not selected:
            selected = {"eight-solid"}
            if not baseline:
                selected.update(("thousand-solid", "eight-thousand"))
        writer.writerow(("build", "case", "phase", "start_ms", "duration_ms", "result"))
        for case in CASES:
            if case[0] in selected:
                phases = []
                _, result = measure(case, baseline, phases)
                for phase, start, duration in phases:
                    writer.writerow((revision, case[0], phase, f"{start:.3f}", f"{duration:.3f}",
                                     result[0]))
        return
    writer.writerow(("build", "case", "count_per_axis", "period_mm", "level", "operation",
                     "solid", "runs", "median_ms", "min_ms", "max_ms", "result", "cells",
                     "triangles", "faces", "edges", "vertices", "solids", "volume_cells",
                     "surface_bound_mm", "display_contact_tests"))
    for case in CASES:
        if selected and case[0] not in selected:
            continue
        samples = [measure(case, baseline) for _ in range(repeats)]
        times = [1000. * t for t, _ in samples]
        result = samples[0][1]
        if any(row != result for _, row in samples):
            raise RuntimeError(f"Inconsistent topology or bounds for {case[0]}")
        writer.writerow((revision, *case, repeats,
                         *(f"{t:.3f}" for t in (median(times), min(times), max(times))), *result))
        stream.flush()


try:
    output = os.getenv("IMPLICIT_CSV")
    if output:
        with open(output, "w", encoding="utf-8", newline="") as destination:
            run(destination)
    else:
        run(sys.stdout)
    print("Native repeat benchmark complete", FreeCAD.Version()[:3], Part.OCC_VERSION, flush=True)
except BaseException:
    traceback.print_exc()
    sys.stderr.flush()
    os._exit(1)
