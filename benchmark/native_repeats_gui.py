# SPDX-License-Identifier: LGPL-2.1-or-later
"""Run in a fresh FreeCAD GUI process with IMPLICIT_GUI_CSV set.

Time actual task buttons through a completed Qt framebuffer swap. The file
contains raw samples in milliseconds and Linux process peak RSS in KiB.
The benchmark starts an empty test document per run, then exits FreeCAD.
IMPLICIT_REVISIT=1 alternates two editable solid sizes within one undo history.
IMPLICIT_REVISIT=fresh drops only the weak lookup before each of those edits.
"""
import csv
import os
import resource
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import Implicit
import ImplicitOCCT as native
from PySide6 import QtCore, QtOpenGLWidgets, QtWidgets


Buttons = QtWidgets.QDialogButtonBox


def wait(condition, why):
    deadline = time.perf_counter() + 120.
    while not condition():
        if time.perf_counter() >= deadline:
            raise TimeoutError(why())
        loop = QtCore.QEventLoop()
        QtCore.QTimer.singleShot(5, loop.quit)
        loop.exec()


def button(role):
    def visible():
        boxes = Gui.getMainWindow().findChildren(Buttons)
        return [b.button(role) for b in boxes if b.isVisible() and b.button(role)
                and b.button(role).isEnabled() and not b.button(role).visibleRegion().isEmpty()]

    wait(lambda: len(visible()) == 1, lambda: f"Missing button {role}")
    return visible()[0]


def frame(view, viewport, start):
    # Request a fresh frame after publication, so UI events while the
    # worker was still running cannot end the measurement early.
    swaps = []

    def swapped():
        swaps.append(time.perf_counter())

    viewport.frameSwapped.connect(swapped)
    try:
        view.redraw()
        wait(lambda: swaps, lambda: "No viewport frame swap")
    finally:
        viewport.frameSwapped.disconnect(swapped)
    return round(1000 * (swaps[0] - start), 3)


def measure(writer, run, counts, build):
    doc = App.newDocument("RepeatBenchmark")
    doc.UndoMode = 1
    view = Gui.activeDocument().activeView()
    Gui.updateGui()
    widgets = Gui.getMainWindow().findChildren(QtOpenGLWidgets.QOpenGLWidget)
    viewport = max((w for w in widgets if w.isVisible()), key=lambda w: w.width() * w.height())
    frame(view, viewport, time.perf_counter())

    start = time.perf_counter()
    Gui.runCommand("Implicit_GyroidBoundary")
    obj, = doc.Objects
    wait(lambda: obj.Proxy._recompute_request is None, lambda: obj.BackendStatus)
    assert obj.Geometry and obj.isValid() and obj.ViewObject.Proxy._mesh
    creation = frame(view, viewport, start)
    seen = set()
    for count in counts:
        if build == "reuse-off":
            # Keep all undo entries and use the exact same executable.
            obj.ViewObject.Proxy._recent_gyroids.clear()
        assert obj.ViewObject.Proxy.doubleClicked(obj.ViewObject)
        Gui.updateGui()
        task = obj.ViewObject.Proxy._task
        wait(task.form.isVisible, lambda: "No gyroid task panel")
        task.controls["BuildSolid"].setChecked(True)
        task.controls["Period"].setValue(10. / count)
        apply = button(Buttons.Apply)
        before = doc.UndoCount
        start = time.perf_counter()
        apply.click()
        started = task.job is not None
        assert started == (build != "reuse-on" or count not in seen)
        seen.add(count)
        wait(lambda: task.job is None, task.status.text)
        assert task.owner and task.view._preview is task.owner, task.status.text()
        preview = frame(view, viewport, start)
        ok = button(Buttons.Ok)
        start = time.perf_counter()
        ok.click()
        wait(lambda: task.closed and obj.Proxy._recompute_request is None, task.status.text)
        commit = frame(view, viewport, start)
        assert doc.UndoCount == before + 1
        assert obj.isValid() and obj.SolidValidated and obj.SolidCount == 1
        assert obj.Period.Value * count == 10. and obj.SurfaceErrorBound.Value <= .1
        assert obj.VolumeLower.Value <= 500. <= obj.VolumeUpper.Value
        assert Implicit.nativeTrimStatus(obj)["verified"]
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(obj, "Edge1")
        Gui.updateGui()
        assert Gui.Selection.getSelectionEx()[0].SubElementNames[0] == "Edge1"
        Gui.Selection.clearSelection()
        Gui.updateGui()
        writer.writerow((build, run, count, creation,
                         preview, commit, obj.DisplayTriangles, obj.SurfaceErrorBound.Value,
                         resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                         os.getenv("LIBGL_ALWAYS_SOFTWARE", "unspecified"), started, doc.UndoCount))
    App.closeDocument(doc.Name)
    Gui.updateGui()


def main():
    baseline = os.getenv("IMPLICIT_BASELINE") == "1"
    counts = [2] if baseline else [2, 5, 10, 20]
    build = "before" if baseline else "after"
    revisit = os.getenv("IMPLICIT_REVISIT", "")
    if revisit:
        if revisit not in ("1", "fresh") or baseline or not hasattr(native, "_weak_trim"):
            raise ValueError("Use IMPLICIT_REVISIT=1 or fresh on the optimized build")
        counts = [10, 20] * 5
        build = "reuse-on" if revisit == "1" else "reuse-off"
    runs = int(os.getenv("IMPLICIT_RUNS", "3"))
    if runs < 1:
        raise ValueError("IMPLICIT_RUNS must be positive")
    Gui.activateWorkbench("ImplicitModelingWorkbench")
    window = Gui.getMainWindow()
    window.showNormal()
    window.resize(1110, 730)
    report = window.findChild(QtWidgets.QDockWidget, "Report view")
    if report:
        report.hide()
    Gui.updateGui()
    with open(os.environ["IMPLICIT_GUI_CSV"], "w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("build", "run", "count_per_axis", "initial_boundary_ms",
                         "apply_ms", "ok_ms", "triangles", "surface_bound_mm",
                         "process_peak_rss_kib", "software_gl", "worker_started", "undo_entries"))
        for run in range(1, runs + 1):
            measure(writer, run, counts, build)
            output.flush()
    print("Native repeat GUI benchmark complete", flush=True)
    window.close()


if App.listDocuments():
    raise RuntimeError("Run this benchmark in a fresh FreeCAD process")
try:
    main()
except BaseException:
    os.write(2, traceback.format_exc().encode())
    os._exit(1)
