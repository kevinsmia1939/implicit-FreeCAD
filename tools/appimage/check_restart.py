#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Run with python3 check_restart.py IMAGE under a disposable X display."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback


def parent(image):
    with tempfile.TemporaryDirectory() as work:
        result = Path(work) / "restart"
        env = dict(os.environ, HOME=work, FREECAD_USER_HOME=work,
                   XDG_CONFIG_HOME=work + "/config", XDG_CACHE_HOME=work + "/cache",
                   XDG_DATA_HOME=work + "/data", XDG_STATE_HOME=work + "/state",
                   IMPLICIT_RESTART_PROBE=str(result))
        subprocess.run([image, str(Path(__file__).resolve())], env=env, check=True, timeout=90)
        deadline = time.monotonic() + 70
        while time.monotonic() < deadline:
            status = result.read_text() if result.exists() else ""
            if status.startswith("PASS"):
                print(status, flush=True)
                return
            if status.startswith("FAIL"):
                raise RuntimeError(status)
            time.sleep(.2)
        raise TimeoutError("FreeCAD did not restart in safe mode")


def in_freecad():
    import FreeCAD as App
    import FreeCADGui as Gui
    from PySide import QtCore, QtWidgets

    result = Path(os.environ["IMPLICIT_RESTART_PROBE"])
    assert not App.listDocuments()

    def accept():
        dialog = QtWidgets.QApplication.activeModalWidget()
        assert isinstance(dialog, QtWidgets.QMessageBox)
        dialog.button(QtWidgets.QMessageBox.Yes).click()

    def probe():
        try:
            if not result.exists():
                assert App.ConfigGet("SafeMode") != "1"
                result.write_text(str(os.getpid()))
                QtCore.QTimer.singleShot(200, accept)
                Gui.runCommand("Std_RestartInSafeMode")
                return
            assert int(result.read_text()) != os.getpid()
            assert App.ConfigGet("SafeMode") == "1"
            import ImplicitOCCT
            import Part

            assert Part.OCC_VERSION.startswith("8.1.")
            assert Path(App.getFreeCADExecutable()).samefile(Path(os.environ["APPDIR"]) / "AppRun")
            result.write_text("PASS: restarted in safe mode, loaded OCCT " + Part.OCC_VERSION)
        except BaseException:
            result.write_text("FAIL: " + traceback.format_exc())
        Gui.getMainWindow().close()

    QtCore.QTimer.singleShot(500, probe)


if "FreeCAD" in sys.modules:
    in_freecad()
elif __name__ == "__main__":
    parent(Path(sys.argv[1]).resolve(strict=True))
