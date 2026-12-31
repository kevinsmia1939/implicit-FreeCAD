# SPDX-License-Identifier: LGPL-2.1-or-later
"""Time solids that use the general builder, with matching native_repeats.py settings."""
import csv
import gc
from math import pi
import os
from statistics import median
import sys
import time
import traceback

import FreeCAD as App
import ImplicitOCCT as native
import Part


def build(case):
    if case == "spherical-cavity":
        carrier = Part.makeBox(4., 4., 4., App.Vector(-2., -2., -2.))
        field = native.bounded_sphere((0.,) * 3, 1., (-3.,) * 3, (3.,) * 3)
        return native.native_body(carrier, field, "cut", tolerance=.1)
    if case == "partial-period":
        carrier = Part.makeBox(9., 10., 10.)
        field = native.gyroid(11., .21, (0.,) * 3, (9., 10., 10.), .1)
    else:
        if case == "cylinder":
            carrier = Part.makeCylinder(3., 10., App.Vector(5., 5., 0.))
        elif case == "drilled":
            blank = Part.makeBox(10., 10., 10.)
            carrier = blank.cut(Part.makeCylinder(1.75, 12., App.Vector(5., 5., -1.)))
        else:
            raise ValueError(case)
        field = native.gyroid(10., 0., (0.,) * 3, (10.,) * 3, .1)
    return native.native_body(carrier, field, "common", tolerance=.1)


def measure(case, baseline):
    gc.collect()
    start = time.perf_counter()
    owner = build(case)
    elapsed = (time.perf_counter() - start) * 1000.
    info = native.inspect_trim(owner)
    assert ("periodic_gyroid" in info) != baseline
    assert not info.get("periodic_gyroid") and info["solid_validated"]
    assert info["contact_pairs"] > 0 and info["native_contact_pairs"] > 0
    assert 0. < info["surface_bound"] <= .1
    assert 0. < info["volume_lower"] <= info["volume_upper"]
    assert info["volume_upper"] - info["volume_lower"] <= info["volume_tolerance"]
    assert info["solid_count"] == (2 if case == "partial-period" else 1)
    # Inversion about the center swaps the signs of the zero-level field
    # and preserves the cylinder and the drilled stock.
    exact = {"spherical-cavity": 64. - 4. * pi / 3.,
             "cylinder": 45. * pi, "drilled": 500. - 5. * pi * 1.75**2}
    if case in exact:
        assert info["volume_lower"] <= exact[case] <= info["volume_upper"]
    return elapsed, tuple(info[k] for k in COLUMNS)


COLUMNS = ("cells", "triangle_count", "face_count", "edge_count", "vertex_count", "shell_count",
           "solid_count", "surface_bound", "volume_lower", "volume_upper",
           "native_contact_pairs", "contact_pairs")


def run(stream):
    repeats = int(os.getenv("IMPLICIT_RUNS", "3"))
    if repeats < 1:
        raise ValueError("IMPLICIT_RUNS must be positive")
    baseline = os.getenv("IMPLICIT_BASELINE") == "1"
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("build", "case", "runs", "median_ms", "min_ms", "max_ms", *COLUMNS))
    for case in ("spherical-cavity", "partial-period", "cylinder", "drilled"):
        samples = [measure(case, baseline) for _ in range(repeats)]
        times = [t for t, _ in samples]
        result = samples[0][1]
        if any(row != result for _, row in samples):
            raise RuntimeError(f"Inconsistent solid for {case}")
        writer.writerow(("before" if baseline else "after", case, repeats,
                         *(f"{t:.3f}" for t in (median(times), min(times), max(times))), *result))
        stream.flush()


try:
    output = os.getenv("IMPLICIT_CSV")
    if output:
        with open(output, "w", encoding="utf-8", newline="") as destination:
            run(destination)
    else:
        run(sys.stdout)
    print("Native carrier benchmark complete", App.Version()[:3], Part.OCC_VERSION, flush=True)
except BaseException:
    traceback.print_exc()
    sys.stderr.flush()
    os._exit(1)
