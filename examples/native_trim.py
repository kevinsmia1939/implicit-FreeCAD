# SPDX-License-Identifier: LGPL-2.1-or-later
"""Open an editable gyroid on its own or clipped by a cylinder or drilled plate."""
from math import pi
import os
import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import Part  # noqa: F401
import ImplicitTrim
from PySide import QtCore


def wait_for_boundary(obj):
    deadline = time.monotonic() + 120.
    while obj.Proxy._recompute_request is not None:
        if time.monotonic() >= deadline:
            raise TimeoutError(obj.BackendStatus)
        loop = QtCore.QEventLoop()
        QtCore.QTimer.singleShot(20, loop.quit)
        loop.exec()
    if not obj.isValid() or obj.Geometry is None:
        raise RuntimeError(obj.BackendStatus)


def check_material(obj, point, expected, volume=None):
    """Check that the demo published the material from its current operands."""
    import ImplicitOCCT as native

    assert native.classify_trim(obj.Geometry, point, .001) == expected
    if obj.BuildSolid:
        import Implicit

        assert obj.SolidValidated and obj.SolidCount == 1
        assert obj.getSubObject("Shell1")
        solid = obj.getSubObject("Solid1")
        query = Implicit.classifyNative(solid, point, .001)
        assert query["solid_validated"] and query["selected_solid"] == 1
        assert query["state"] == expected and query["region"] == int(expected == "inside")
        assert 0. < obj.VolumeLower.Value <= obj.VolumeUpper.Value
        if volume is not None:
            assert obj.VolumeLower.Value <= volume <= obj.VolumeUpper.Value


def drilled_plate(doc):
    stock = doc.addObject("Part::Box", "Stock")
    stock.Length, stock.Width, stock.Height = 8., 8., 7.
    stock.Placement = App.Placement(App.Vector(1., 1., 1.5), App.Rotation())
    for name, x in (("First", 3.), ("Second", 7.)):
        bit = doc.addObject("Part::Cylinder", name + "Bore")
        bit.Radius, bit.Height = 1., 9.
        bit.Placement = App.Placement(App.Vector(x, 5., .5), App.Rotation())
        cut = doc.addObject("Part::Cut", name + "Cut")
        cut.Base, cut.Tool = stock, bit
        stock.Visibility = bit.Visibility = False
        stock = cut
    return stock


def make_example(mode, build_solid=False):
    Gui.activateWorkbench("ImplicitModelingWorkbench")
    if mode == "gyroid":
        doc = App.newDocument("EditableGyroid")
        gyroid = ImplicitTrim.create_gyroid(doc, build_solid=build_solid)
        wait_for_boundary(gyroid)
        App.Console.PrintMessage(
            f"Double-click {gyroid.Label} in the tree. Try a period of 5 mm for two repeats "
            "per axis. Apply previews your edit and OK saves it to the model.\n")
        return gyroid
    plate = mode == "plate"
    doc = App.newDocument("GyroidPlate" if plate else "GyroidCylinder")
    doc.Label = "Gyroid in a drilled plate" if plate else "Gyroid in a cylinder"
    gyroid = ImplicitTrim.create_gyroid(doc)
    if plate:
        gyroid.IsoValue = .173
        doc.recompute()
    wait_for_boundary(gyroid)
    doc.openTransaction("Add drilled plate" if plate else "Add cylinder")
    if plate:
        carrier = drilled_plate(doc)
        parameter = "FirstBore radius"
    else:
        carrier = doc.addObject("Part::Cylinder", "Cylinder")
        carrier.Radius, carrier.Height = 3., 10.
        carrier.Placement = App.Placement(App.Vector(5., 5., 0.), App.Rotation())
        parameter = "cylinder radius"
    doc.recompute()
    doc.commitTransaction()
    boundary = ImplicitTrim.create(gyroid, carrier, "Common", hide_operands=True, build_solid=build_solid)
    view = Gui.activeDocument().activeView()
    view.viewAxonometric()
    view.fitAll()
    App.Console.PrintMessage(
        f"Select a face, edge or vertex of {boundary.Label}. "
        f"Edit the {parameter} or double-click the gyroid to change its period. "
        "Switch Operation to Cut to keep the opposite side.\n")
    return boundary


try:
    mode = os.environ.get("IMPLICIT_TRIM_DEMO", "trim")
    build_solid = os.environ.get("IMPLICIT_DEMO_SOLID") == "1"
    result = make_example(mode, build_solid)
    if build_solid:
        if not result.SolidValidated:
            raise RuntimeError(result.BackendStatus)
        App.Console.PrintMessage(
            f"{result.SolidCount} solid(s), {result.ShellCount} shell(s). "
            f"Material volume between {result.VolumeLower} and {result.VolumeUpper}.\n")
    if os.environ.get("IMPLICIT_DEMO_CHECK") == "1":
        expected = {"gyroid": (13, 30, 19), "plate": (21, 60, 40), "trim": (8, 18, 12)}[mode]
        assert (result.FaceCount, result.EdgeCount, result.VertexCount) == expected
        assert [o for o in result.Document.Objects if o.Visibility] == [result]
        assert result.ViewObject.PreviewState == "Checked native boundary"
        assert result.SolidValidated == build_solid
        if mode == "gyroid":
            point = (8.25,)*3
            check_material(result, point, "inside", 500.)
            assert result.Document.Objects == [result] and result.Period.Value == 10.
            assert result.Length.Value == result.Width.Value == result.Height.Value == 10.
            assert result.PointContacts == 2 and result.SurfaceErrorBound.Value <= .1
            result.Period = 5.
            result.Document.recompute()
            wait_for_boundary(result)
            assert result.FaceCount == 25 and result.SurfaceErrorBound.Value <= .1
            check_material(result, point, "outside", 500.)
        elif mode == "plate":
            # A point between radii 0.85 and 1 enters the retained material
            # when the first bore shrinks. Both Part cuts must recompute.
            point = (3.925, 5., 5.)
            check_material(result, point, "outside")
            result.Document.FirstBore.Radius = .85
            result.Document.recompute()
            wait_for_boundary(result)
            check_material(result, point, "inside")
        else:
            point = (3.5, 5., 5.)
            check_material(result, point, "inside", 45.*pi)
            result.Carrier.Radius = 2.
        result.Operation = "Cut"
        result.Document.recompute()
        wait_for_boundary(result)
        assert result.FaceCount and 0. < result.SurfaceErrorBound.Value <= .1
        assert all(result.getSubObject(name) for name in ("Face1", "Edge1", "Vertex1"))
        check_material(result, point, "inside" if mode == "gyroid" else "outside",
                       {"gyroid": 500., "trim": 20.*pi, "plate": None}[mode])
        if build_solid:
            assert result.SolidValidated and result.SolidCount == result.RegionCount
            assert result.ShellCount >= result.SolidCount > 0
            print(f"Native {mode} solid demo verified", flush=True)
        else:
            print({"gyroid": "Editable gyroid demo verified", "plate": "Drilled plate demo verified",
                   "trim": "Native trim demo verified"}[mode], flush=True)
        App.closeDocument(result.Document.Name)
        Gui.getMainWindow().close()
except BaseException:
    if os.environ.get("IMPLICIT_DEMO_CHECK") == "1":
        traceback.print_exc()
        os._exit(1)
    raise
