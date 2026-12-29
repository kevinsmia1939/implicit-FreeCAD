# SPDX-License-Identifier: LGPL-2.1-or-later
"""Two instances of one editable gyroid with a measured edge and an extruded cap."""
import math
import os
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import ImplicitOCCT as native
from ImplicitConsumers import select
import ImplicitReference
import ImplicitTrim
import MeasureGui  # noqa: F401  Load the measurement view providers.
import Part  # noqa: F401
from PySide import QtCore


def ready(obj):
    deadline = time.monotonic() + 120.
    while obj.Proxy._recompute_request is not None:
        if time.monotonic() > deadline:
            raise TimeoutError(obj.BackendStatus)
        loop = QtCore.QEventLoop()
        QtCore.QTimer.singleShot(25, loop.quit)
        loop.exec()
    if not obj.isValid() or not obj.Geometry or not obj.SolidValidated:
        raise RuntimeError(obj.BackendStatus)


def make_example():
    Gui.activateWorkbench("ImplicitModelingWorkbench")
    doc = App.newDocument("NativeReferences")
    doc.Label = "One gyroid, two instances"
    source = ImplicitTrim.create_gyroid(doc, build_solid=True)
    source.Label = "Editable gyroid"
    source.IsoValue = .23
    doc.recompute()
    doc.commitTransaction()
    ready(source)
    root = doc.addObject("App::Part", "Cell")
    root.Label = "Placed instance"
    root.Placement = App.Placement(App.Vector(17., 0., 0.), App.Rotation(12., 0., 0.))
    link = doc.addObject("App::Link", "Instance")
    link.LinkedObject = source
    link.LinkTransform = True
    root.addObject(link)
    doc.recompute()
    doc.commitTransaction()

    # Find the largest planar top cap using conventional geometry only.
    caps = []
    for i, owner in enumerate(native.inspect_trim(source.Geometry)["sources"], 1):
        if owner:
            face = native.trim_face(source.Geometry, i)
            if abs(face.CenterOfMass.z - source.Height.Value) < 1.e-7:
                caps.append((face.Area, i))
    _, top = max(caps)
    ref = ImplicitReference.create(root, "Instance.Face%d" % top)
    ref.Label = "Top cap reference"
    ref.ViewObject.Visibility = False
    pad = doc.addObject("Part::Extrusion", "Extension")
    pad.Label = "Conventional cap extension"
    pad.Base, pad.DirMode = ref, "Normal"
    pad.LengthFwd, pad.Solid = 2., True
    pad.ViewObject.ShapeColor = (.96, .64, .29)
    doc.recompute()
    doc.commitTransaction()

    edge = select(root, "Instance.Edge1")
    length = doc.addObject("Measure::MeasureLength", "EdgeLength")
    length.Elements = [(root, [edge.path])]
    doc.recompute()
    doc.commitTransaction()
    if not pad.isValid() or pad.Shape.isNull() or not length.isValid():
        raise RuntimeError("The live references did not resolve")
    view = Gui.activeDocument().activeView()
    view.viewAxonometric()
    view.fitAll()
    Gui.updateGui()
    App.Console.PrintMessage(
        "Double-click Editable gyroid and change the level from 0.23 to 0.24. "
        "Apply shows the candidate. OK updates both instances, the cap extension "
        "and the measured edge. Undo restores the original level.\n")
    return doc


def verify(doc):
    source, pad, length = doc.GyroidBoundary, doc.Extension, doc.EdgeLength
    ready(source)
    assert source.SurfaceErrorBound.Value <= .1 and source.SolidCount == 2
    assert not hasattr(source, "Shape") and Part.getShape(doc.Cell, "").isNull()
    assert pad.isValid() and pad.Shape.isValid() and len(pad.Shape.Solids) == 1
    cap = select(pad.Base.Source[0], pad.Base.Source[1][0])
    assert cap.kind == "cap" and 0. < pad.Base.ErrorBound.Value <= .1
    # Compare like-for-like integrations of the curved cap. Default OCCT
    # area and volume quadratures have different numerical errors.
    face = cap.part_copy()[0]
    expected = face.extrude(App.Vector(0., 0., 2.))
    assert math.isclose(pad.Shape.Volume, expected.Volume, rel_tol=1.e-7)
    assert abs(pad.Shape.BoundBox.ZLength - 2.) < 1.e-5
    edge = select(doc.Cell, length.Elements[0][1][0])
    assert length.isValid() and math.isclose(edge.part_copy()[0].Length, length.Length.Value, rel_tol=1.e-7)
    return pad.Shape.Volume, length.Length.Value


try:
    example = make_example()
    if os.environ.get("IMPLICIT_DEMO_CHECK") == "1":
        initial = verify(example)
        example.openTransaction("Edit gyroid level")
        example.GyroidBoundary.IsoValue = .24
        example.recompute()
        example.commitTransaction()
        assert example.GyroidBoundary.Geometry is None
        assert example.Extension.Base.Shape.isNull() and not example.Extension.Base.isValid()
        assert example.Extension.Shape.isNull() and not example.Extension.isValid()
        changed = verify(example)
        assert all(abs(a - b) > .001 for a, b in zip(initial, changed))
        example.undo()
        example.recompute()
        assert verify(example) == initial
        example.redo()
        example.recompute()
        assert verify(example) == changed
        App.closeDocument(example.Name)
        print("Native references demo verified", flush=True)
        Gui.getMainWindow().close()
except BaseException:
    if os.environ.get("IMPLICIT_DEMO_CHECK") == "1":
        traceback.print_exc()
        os._exit(1)
    raise
