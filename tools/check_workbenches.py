# SPDX-License-Identifier: LGPL-2.1-or-later
"""Run inside a fresh FreeCAD GUI process with an isolated user profile."""

import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui


def check_workbenches():
    # Suppress the first-run BIM welcome dialog during automated activation.
    App.TestEnvironment = True
    required = {
        name + "Workbench"
        for name in (
            "Assembly BIM CAM Draft Fem ImplicitModeling Inspection Material Mesh "
            "OpenSCAD Part PartDesign Points ReverseEngineering Robot Sketcher "
            "Spreadsheet Surface TechDraw Test"
        ).split()
    }
    available = set(Gui.listWorkbenches()) - {"NoneWorkbench"}
    if "BIM" in App.ConfigGet("DisabledAddons").split(";"):
        required.remove("BIMWorkbench")
        if "BIMWorkbench" in available:
            raise RuntimeError("The disabled BIM workbench was registered")
    missing = required - available
    if missing:
        raise RuntimeError(f"Missing workbenches: {sorted(missing)}")

    doc = App.newDocument("WorkbenchCheck")
    for name in sorted(available):
        Gui.activateWorkbench(name)
        Gui.updateGui()
        active = Gui.activeWorkbench().name()
        if active != name:
            raise RuntimeError(f"Requested {name}, got {active}")
    App.closeDocument(doc.Name)
    os.write(2, f"Activated {len(available)} workbenches\n".encode())


if App.listDocuments():
    raise RuntimeError("Run this check in a fresh FreeCAD process with no documents open")

try:
    check_workbenches()
except Exception:
    os.write(2, traceback.format_exc().encode())
    os._exit(1)
Gui.getMainWindow().close()
