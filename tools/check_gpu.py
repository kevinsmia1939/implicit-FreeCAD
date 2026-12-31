# SPDX-License-Identifier: LGPL-2.1-or-later
"""Linux FreeCAD viewport check. Run through check_gpu.sh."""
import ctypes
import os
import time
import traceback
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
import Part
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtOpenGLWidgets import QOpenGLWidget

out = Path(os.environ["FC_GPU_CHECK"])


def report(message):
    with (out / "result.txt").open("a") as log:
        print(message, file=log, flush=True)


def frame():
    widgets = [w for w in Gui.getMainWindow().findChildren(QOpenGLWidget)
               if w.isVisible() and w.isValid() and w.width() > 100 and w.height() > 100]
    if not widgets:
        raise RuntimeError("No visible OpenGL viewport with a valid context")
    widget = max(widgets, key=lambda w: w.width() * w.height())
    widget.makeCurrent()
    try:
        gl = ctypes.CDLL("libGL.so.1")
        gl.glGetString.restype = ctypes.c_char_p
        vendor, renderer, version = [(gl.glGetString(key) or b"").decode()
                                     for key in (0x1F00, 0x1F01, 0x1F02)]
    finally:
        widget.doneCurrent()
    report(f"Vendor {vendor}\nRenderer {renderer}\nOpenGL {version}")
    image = widget.grabFramebuffer()
    if image.isNull():
        raise RuntimeError("Framebuffer readback failed")
    return image, renderer


def check():
    try:
        doc = App.newDocument("GpuCheck")
        box = doc.addObject("Part::Feature", "DrilledBlock")
        box.Shape = Part.makeBox(30, 18, 8).cut(
            Part.makeCylinder(5, 12, App.Vector(10, 9, -2)))
        doc.recompute()
        view = Gui.activeDocument().activeView()
        view.viewAxonometric()
        view.fitAll()
        Gui.updateGui()
        first, renderer = frame()
        view.viewTop()
        # A normal profile animates camera changes. Let Qt finish the
        # transition before comparing the two framebuffers.
        deadline = time.monotonic() + 10
        while not view.getCameraOrientation().isSame(App.Rotation(), 1e-6):
            if time.monotonic() >= deadline:
                raise RuntimeError("Timed out waiting for the top view")
            loop = QEventLoop()
            QTimer.singleShot(20, loop.quit)
            loop.exec()
        Gui.updateGui()
        second, other = frame()
        for name, image in (("axonometric", first), ("top", second)):
            if not image.save(str(out / (name + ".png"))):
                raise RuntimeError("Could not save framebuffer")
        if first.size() != second.size() or first == second:
            raise RuntimeError("No comparable change between views")
        name = renderer.lower()
        software = ("llvmpipe", "softpipe", "swrast", "software", "swiftshader", "lavapipe")
        if renderer != other or any(tag in name for tag in software):
            raise RuntimeError("Software or inconsistent renderer")
        if not any(tag in name for tag in ("nvidia", "geforce", "radeon", "intel", "quadro")):
            raise RuntimeError("Unrecognized GPU, inspect renderer manually")
        App.closeDocument(doc.Name)
        report("PASS")
        Gui.getMainWindow().close()
    except Exception:
        report(traceback.format_exc())
        os._exit(1)


QTimer.singleShot(2000, check)
