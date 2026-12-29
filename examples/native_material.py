# SPDX-License-Identifier: LGPL-2.1-or-later
"""Keep a cylindrical part of a gyroid, then drill through the native result."""
from math import pi
import os
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import ImplicitMaterial as material
import ImplicitTrim
import Part
from PySide import QtCore


def ready(*features):
    deadline = time.monotonic() + 120.
    while any(obj.Proxy._recompute_request is not None for obj in features):
        if time.monotonic() > deadline:
            raise TimeoutError([obj.BackendStatus for obj in features])
        loop = QtCore.QEventLoop()
        QtCore.QTimer.singleShot(25, loop.quit)
        loop.exec()
    for obj in features:
        if not obj.isValid() or not obj.Geometry or not obj.SolidValidated:
            raise RuntimeError(obj.BackendStatus)


def make_example():
    Gui.activateWorkbench("ImplicitModelingWorkbench")
    doc = App.newDocument("NativeMaterial")
    doc.Label = "Clipped and drilled gyroid"
    source = ImplicitTrim.create_gyroid(doc, build_solid=True)
    source.Label = "Editable gyroid"
    stock = doc.addObject("Part::Cylinder", "Stock")
    stock.Radius, stock.Height = 3., 10.
    stock.Placement.Base = App.Vector(5., 5., 0.)
    bit = doc.addObject("Part::Cylinder", "Bore")
    bit.Radius, bit.Height = 1., 12.
    bit.Placement.Base = App.Vector(5., 5., -1.)
    doc.recompute()
    doc.commitTransaction()
    ready(source)
    core = material.create(source, stock, name="Core", hide_operands=True)
    core.Label = "Gyroid in cylinder"
    doc.recompute()
    doc.commitTransaction()
    drilled = material.create(core, bit, "Cut", name="Drilled", hide_operands=True)
    drilled.Label = "Drilled gyroid"
    drilled.ViewObject.SurfaceColor = (.47, .78, .74)
    doc.recompute()
    doc.commitTransaction()
    ready(source, core, drilled)
    view = Gui.activeDocument().activeView()
    view.viewAxonometric()
    view.fitAll()
    Gui.updateGui()
    App.Console.PrintMessage(
        "Select Bore and set its Radius to 1.2 mm. The drilled solid updates. "
        "Undo returns the bore to 1 mm. Double-click Editable gyroid to change the field.\n")
    return doc


def verify(doc):
    source, core, result = doc.GyroidBoundary, doc.Core, doc.Drilled
    ready(source, core, result)
    assert (core.Base, core.Tool, core.Operation) == (source, doc.Stock, "Common")
    assert (result.Base, result.Tool, result.Operation) == (core, doc.Bore, "Cut")
    assert result.Visibility and not any(o.Visibility for o in (source, core, doc.Stock, doc.Bore))
    assert not hasattr(result, "Shape") and Part.getShape(result, "").isNull()
    assert result.getSubObject("Solid1") and result.getSubObject("Edge1")
    # Inversion about the cell centre exchanges the two signs.
    outer = doc.Stock.Radius.Value**2
    inner = doc.Bore.Radius.Value**2
    for obj, volume in ((source, 500.), (core, 5.*pi*outer), (result, 5.*pi*(outer-inner))):
        assert obj.SurfaceErrorBound.Value <= .1
        assert obj.VolumeLower.Value <= volume <= obj.VolumeUpper.Value, (obj.Label, volume)
    return result.VolumeLower.Value, result.VolumeUpper.Value


try:
    example = make_example()
    if os.environ.get("IMPLICIT_DEMO_CHECK") == "1":
        initial = verify(example)
        example.openTransaction("Resize bore")
        example.Bore.Radius = 1.2
        example.recompute()
        example.commitTransaction()
        assert example.Drilled.Geometry is None and example.Core.SolidValidated
        changed = verify(example)
        assert changed[1] < initial[0]
        example.undo()
        example.recompute()
        assert verify(example) == initial
        example.redo()
        example.recompute()
        assert verify(example) == changed
        App.closeDocument(example.Name)
        print("Native material demo verified", flush=True)
        Gui.getMainWindow().close()
except BaseException:
    if os.environ.get("IMPLICIT_DEMO_CHECK") == "1":
        traceback.print_exc()
        os._exit(1)
    raise
