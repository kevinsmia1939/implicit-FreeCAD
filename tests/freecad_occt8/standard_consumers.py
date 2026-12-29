# SPDX-License-Identifier: LGPL-2.1-or-later
"""Run the fork's ordinary FreeCAD suites with the native module also loaded."""
import importlib
import os
import sys
import traceback
import unittest

import FreeCAD as App
import Implicit  # noqa: F401
import Measure  # noqa: F401
import Mesh  # noqa: F401
import Part  # noqa: F401


def run(names):
    count = 0
    for name in names:
        module = importlib.import_module(name)
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        result = unittest.TextTestRunner(verbosity=1, stream=sys.stderr).run(suite)
        if not result.testsRun or not result.wasSuccessful() or result.skipped:
            raise RuntimeError(f"Incomplete FreeCAD regression suite {name} ({module.__file__})")
        count += result.testsRun
        print(f"Standard {name} passed {result.testsRun}", flush=True)
    return count


try:
    if App.GuiUp:
        import FreeCADGui as Gui
        import MeasureGui  # noqa: F401
        import MeshGui  # noqa: F401

        Gui.activateWorkbench("PartWorkbench")
        total = run(("TestPartGui", "MeshTestsGui", "TestGroupVisibilityRestoreGui",
                     "TestGuiRecompute"))
        # TestViewProviderLink locates the face from all non-white pixels.
        # The navigation overlay otherwise shifts its samples off the face
        # on smaller displays. Leave the upstream images and assertions intact.
        view = App.ParamGet("User parameter:BaseApp/Preferences/View")
        cube = view.GetBool("ShowNaviCube", True)
        try:
            view.SetBool("ShowNaviCube", False)
            total += run(("TestViewProviderLink",))
        finally:
            view.SetBool("ShowNaviCube", cube)
        total += run(("TestGuiDocument", "TestLinkSuppression"))
        print("Standard FreeCAD GUI consumers passed", total, flush=True)
    else:
        total = run(("TestPartApp", "MeshTestsApp", "TestDocument", "TestRecompute"))
        print("Standard FreeCAD App consumers passed", total, flush=True)
except BaseException:
    traceback.print_exc()
    os._exit(1)
finally:
    if App.GuiUp:
        Gui.getMainWindow().close()
