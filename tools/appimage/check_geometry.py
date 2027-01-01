# SPDX-License-Identifier: LGPL-2.1-or-later
"""Run inside the AppImage with a disposable profile and no open documents."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore


def log(*words):
    os.write(2, (" ".join(map(str, words)) + "\n").encode())


def wait(done):
    deadline = time.monotonic() + 120
    while not done():
        if time.monotonic() > deadline:
            raise TimeoutError("Timed out waiting for the packaged GUI")
        loop = QtCore.QEventLoop()
        QtCore.QTimer.singleShot(30, loop.quit)
        loop.exec()
    Gui.updateGui()


def check_bim(tmp):
    Gui.activateWorkbench("BIMWorkbench")
    assert Gui.activeWorkbench().name() == "BIMWorkbench"
    import Arch
    import Part

    doc = App.newDocument("PackagedBIM")
    wall = Arch.makeWall(length=2000, width=200, height=3000)
    doc.recompute()
    assert wall.Shape.isValid() and abs(wall.Shape.Volume - 1.2e9) < .001
    name = wall.Name
    doc.saveAs(str(tmp / "Wall.FCStd"))
    App.closeDocument(doc.Name)
    doc = App.openDocument(str(tmp / "Wall.FCStd"))
    doc.recompute()
    wall = doc.getObject(name)
    assert wall.isValid() and wall.Shape.isValid()
    wall.Shape.exportStep(str(tmp / "Wall.step"))
    step = Part.read(str(tmp / "Wall.step"))
    assert step.isValid() and abs(step.Volume - 1.2e9) < .01
    log("BIM wall and conventional STEP round trip passed")
    App.closeDocument(doc.Name)


def check_examples(folder):
    import Implicit
    import ImplicitOCCT as native

    Gui.activateWorkbench("ImplicitModelingWorkbench")
    assert Gui.activeWorkbench().name() == "ImplicitModelingWorkbench"
    for filename, pitch, faces in [
        ("First-Gyroid.FCStd", 10., 13),
        ("Gyroid-1000-10mm.FCStd", 1., 121),
        ("Gyroid-8000-10mm.FCStd", .5, 241),
        ("Gyroid-Cap-Extrusion.FCStd", 10., 13),
    ]:
        doc = App.openDocument(str(folder / filename))
        obj = doc.GyroidBoundary
        wait(lambda: obj.Proxy._recompute_request is None and obj.Geometry is not None)
        doc.recompute()
        assert obj.isValid() and obj.ViewObject.Proxy._mesh
        assert Implicit.nativeTrimStatus(obj)["verified"]
        assert obj.SolidValidated and obj.SolidCount == 1
        assert obj.FaceCount == faces and obj.Period.Value == pitch
        assert obj.VolumeLower.Value <= 500. <= obj.VolumeUpper.Value
        assert 0. < obj.SurfaceErrorBound.Value <= .1
        assert native.inspect_trim(obj.Geometry)["face_count"] == faces
        for name in ("Face1", "Edge1", "Vertex1", "Shell1", "Solid1"):
            assert obj.getSubObject(name), name
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(obj, name)
            assert Gui.Selection.getSelectionEx()[0].SubElementNames[0] == name
        Gui.Selection.clearSelection()
        if filename == "Gyroid-Cap-Extrusion.FCStd":
            extension = doc.Extrude
            assert extension.Base == doc.NativeReference and doc.NativeReference.Source[0] == obj
            assert extension.Solid and extension.Shape.isValid()
            assert abs(extension.Shape.BoundBox.ZMax - 12.) < .001
            doc.openTransaction("Verify the cap length")
            extension.LengthFwd = 3.
            doc.recompute()
            doc.commitTransaction()
            assert abs(extension.Shape.BoundBox.ZMax - 13.) < .001
            doc.undo()
            doc.recompute()
            assert extension.Shape.isValid() and abs(extension.Shape.BoundBox.ZMax - 12.) < .001
        log(filename, "passed", faces, "faces, bound", obj.SurfaceErrorBound)
        App.closeDocument(doc.Name)


def check_imports(root):
    import av
    import Fem
    import Implicit
    import ImplicitOCCT
    import lark
    import numpy
    import Part
    import PySide6
    from pivy import coin
    from vtkmodules import vtkCommonCore

    assert Part.OCC_VERSION.startswith("8.1."), Part.OCC_VERSION
    for repo, revision in (("OCCT", Part.OCC_VERSION.rsplit("-", 1)[-1]),
                           ("FreeCAD", App.Version()[7])):
        source = (root / "usr/share/licenses" / repo / "source.txt").read_text().strip()
        assert revision and source.rsplit("/", 1)[-1].startswith(revision), source
    assert Fem.getVtkVersion() == vtkCommonCore.vtkVersion.GetVTKVersion()
    assert Fem.isVtkCompatible(vtkCommonCore.vtkBitArray())
    assert Path(App.getFreeCADExecutable()).samefile(root / "AppRun")
    for mod in (av, Fem, Implicit, ImplicitOCCT, lark, numpy, Part, PySide6, coin, vtkCommonCore):
        assert Path(mod.__file__).resolve().is_relative_to(root), mod.__file__
    assert Path(sys.prefix).resolve() == root / "usr", sys.prefix
    python_home = subprocess.check_output(
        [sys.executable, "-c", "import numpy, sys; print(sys.prefix)"], text=True
    ).strip()
    assert Path(python_home).resolve() == root / "usr", python_home
    paths = {Path(line.split(maxsplit=5)[5]) for line in Path("/proc/self/maps").read_text().splitlines()
             if "/" in line and ".so" in line}
    for path in paths:
        if path.name.startswith(("libTK", "libFreeCAD", "libCoin", "libvtk", "libQt6", "libpython")):
            assert path.is_relative_to(root), path
    log("Packaged modules verified", Part.OCC_VERSION, "VTK", Fem.getVtkVersion())


def run():
    assert not App.listDocuments(), "Use a fresh GUI session"
    App.TestEnvironment = True
    root = Path(os.environ["APPDIR"]).resolve()
    assert Path(App.getHomePath()).resolve() == root / "usr"
    with tempfile.TemporaryDirectory() as work:
        check_bim(Path(work))
        check_examples(root / "usr/share/examples")
    check_imports(root)
    log("Packaged geometry checks passed")


try:
    run()
except BaseException:
    log(traceback.format_exc())
    os._exit(1)
Gui.getMainWindow().close()
