#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
"""Stage a private, relocatable x86-64 openSUSE runtime for the native fork."""
import argparse
import mmap
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import rpm


TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
FC = ROOT / "build-freecad-occt8"
OCCT = ROOT / "build-occt-implicit/lin64/gcc/lib"
SYSTEM = Path("/usr/lib64")
PY = f"python{sys.version_info.major}.{sys.version_info.minor}"
# Include the neutral GLVND and Vulkan loaders. Use the user's graphics
# driver and its matching buffer management libraries.
HOST = re.compile(r"lib(?:drm|gbm)\.so\.")
PYSIDE = set("""
    QtCore QtDBus QtGui QtWidgets QtNetwork QtOpenGL QtOpenGLWidgets QtPrintSupport
    QtQml QtQuick QtQuickWidgets QtSql QtSvg QtSvgWidgets QtTest QtUiTools QtWebChannel
    QtWebEngineCore QtWebEngineWidgets QtWebSockets QtXml QtConcurrent QtHelp
""".split())
PACKAGES = """
    PySide6 shiboken6 vtk vtkmodules numpy scipy sympy mpmath PIL matplotlib mpl_toolkits
    cycler contourpy fontTools kiwisolver pyparsing dateutil six packaging requests
    charset_normalizer certifi urllib3 idna yaml lxml defusedxml ply openpyxl et_xmlfile
    typing_extensions
""".split()
PLUGINS = """
    platforms/libqxcb.so platforms/libqoffscreen.so platforms/libqminimal.so
    platforms/libqwayland.so iconengines/libqsvgicon.so imageformats/libq*.so
    xcbglintegrations/*.so wayland-decoration-client/*.so wayland-shell-integration/*.so
    wayland-graphics-integration-client/libqt-plugin-wayland-egl.so
    platforminputcontexts/libcomposeplatforminputcontextplugin.so
    platforminputcontexts/libibusplatforminputcontextplugin.so
    printsupport/*.so sqldrivers/libqsqlite.so tls/*.so networkinformation/libq*.so
""".split()


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def elf(path):
    if path.is_symlink() or not path.is_file():
        return False
    with path.open("rb") as stream:
        return stream.read(4) == b"\x7fELF"


def run(*args):
    return subprocess.check_output(args, text=True, env=dict(os.environ, LC_ALL="C"))


def pack_python(usr, origins):
    """Use only the system interpreter's explicit runtime packages, never ~/.local."""
    std = SYSTEM / PY
    dst = usr / "lib64" / PY
    site = dst / "site-packages"
    roots = (std / "site-packages", Path("/usr/lib") / PY / "site-packages")

    def skip(dirname, entries):
        excluded = {
            "__pycache__", "test", "tests", "site-packages", "idlelib", "ensurepip",
            "tkinter", "turtledemo", "venv", "config-3.13-x86_64-linux-gnu",
        }
        for name in entries:
            if name.endswith((".pyc", ".pyo", ".a", ".o", ".pyi", ".pxd", ".pyx")):
                excluded.add(name)
            if name.startswith("_tkinter."):
                excluded.add(name)
            if Path(dirname).name == "PySide6" and name.startswith("Qt") and name.split(".")[0] not in PYSIDE:
                excluded.add(name)
        return excluded

    shutil.copytree(std, dst, ignore=skip)
    # FreeCAD installs its python namespace under the configure-time prefix.
    namespaces = list(usr.glob(f"*/lib/{PY}/site-packages/freecad"))
    if len(namespaces) != 1:
        raise RuntimeError(f"Unexpected FreeCAD namespace layout: {namespaces}")
    shutil.copytree(namespaces[0], usr / "Ext/freecad", dirs_exist_ok=True, ignore=skip)
    shutil.rmtree(usr / "local")
    local = {"lark": FC / "lib/lark", "av": FC / "Ext/av"}
    for package in PACKAGES + [name for name, src in local.items() if not src.is_dir()]:
        source = next((base / name for base in roots for name in (package, package + ".py")
                       if (base / name).exists()), None)
        if source is None:
            raise RuntimeError(f"Missing system Python dependency {package}")
        if source.is_dir():
            shutil.copytree(source, site / package, ignore=skip)
        else:
            copy(source, site / source.name)
    # Some tools query the distributions instead of importing the module.
    distributions = {s.lower() for s in PACKAGES} | {"pillow", "python_dateutil", "pyyaml"}
    distributions.update(name for name, src in local.items() if not src.is_dir())
    for base in roots:
        for folder in base.glob("*.dist-info"):
            if folder.name.partition("-")[0].lower() in distributions:
                for entry in ("METADATA", "WHEEL", "entry_points.txt", "top_level.txt"):
                    if (folder / entry).is_file():
                        copy(folder / entry, site / folder.name / entry)
    for path in dst.rglob("*"):
        if path.is_file():
            rel = path.relative_to(dst)
            origin = next((root / rel for root in (std, Path("/usr/lib") / PY) if (root / rel).is_file()), None)
            if origin:
                origins.add(origin)
    for name, src in local.items():
        if src.is_dir():
            shutil.copytree(src, site / name, ignore=skip)
    if local["lark"].is_dir():
        dist, = (FC / "lib").glob("lark-*.dist-info")
        copy(dist / "METADATA", site / dist.name / "METADATA")
        shutil.copytree(dist / "licenses", usr / "share/licenses/lark")
    if local["av"].is_dir():
        copy(local["av"].resolve().parent / "LICENSE.txt", usr / "share/licenses/av/LICENSE.txt")
    # Use the same platlib and purelib tree on all hosts.
    (usr / "lib").symlink_to("lib64")
    copy(Path("/usr/bin") / PY, usr / "libexec" / PY)
    copy(TOOLS / "python", usr / "bin" / PY)
    origins.add((Path("/usr/bin") / PY).resolve())


def pack_qt(usr, origins):
    plugins = SYSTEM / "qt6/plugins"
    for pattern in PLUGINS:
        for path in plugins.glob(pattern):
            copy(path, usr / "plugins" / path.relative_to(plugins))
            origins.add(path)
    for subdir in ["resources", "translations/qtwebengine_locales"]:
        source = Path("/usr/share/qt6") / subdir
        shutil.copytree(source, usr / subdir)
        origins.update(p for p in source.rglob("*") if p.is_file())
    for qm in Path("/usr/share/qt6/translations").glob("qtbase_*.qm"):
        copy(qm, usr / "translations" / qm.name)
        origins.add(qm)
    helper = Path("/usr/libexec/qt6/QtWebEngineProcess")
    copy(helper, usr / "libexec/QtWebEngineProcess")
    origins.add(helper)
    for subdir in ("bin", "lib64", "libexec"):
        (usr / subdir / "qt.conf").write_text(
            "[Paths]\nPrefix=..\nLibraries=lib64\nPlugins=plugins\nLibraryExecutables=libexec\n"
            "Translations=translations\nData=.\n")


def needed(blobs):
    """Read ELF metadata without executing staged code or consulting the user site."""
    for start in range(0, len(blobs), 96):
        text = run("readelf", "--wide", "--dynamic", *blobs[start:start+96])
        for name in re.findall(r"\(NEEDED\).*?\[(.*?)\]", text):
            if "/" in name:
                raise RuntimeError(f"Absolute dependency {name}")
            yield name


def dependencies(usr, origins):
    lib = usr / "lib64"
    batch = [p for p in usr.rglob("*") if elf(p)]
    # OpenSSL, Qt and glibc load some backends by name rather than DT_NEEDED.
    extra = {"libssl.so.3", "libcrypto.so.3", "ld-linux-x86-64.so.2"}
    extra.update(p.name for p in SYSTEM.glob("libnss_*.so.2")
                 if p.name in ("libnss_dns.so.2", "libnss_files.so.2"))
    known = set()
    while batch:
        queue = (set(needed(batch)) | extra) - known
        known.update(queue)
        batch = []
        for name in sorted(queue):
            if HOST.match(name):
                continue
            dst = lib / name
            if dst.is_file():
                continue
            if name.startswith("libTK"):
                if not name.endswith(".so.8.1"):
                    raise RuntimeError(f"Foreign OCCT toolkit requested: {name}")
                path = OCCT / name
            else:
                if name.startswith(("libFreeCAD", "libImplicit", "libCoin.")):
                    raise RuntimeError(f"Missing library from the native build: {name}")
                path = next((base / name for base in (SYSTEM, SYSTEM / "libproxy",
                                                       SYSTEM / "pulseaudio")
                             if (base / name).is_file()), SYSTEM / name)
                origins.add(path.resolve())
            if not path.is_file():
                raise RuntimeError(f"Cannot resolve {name} in the approved library directories")
            copy(path, dst)
            batch.append(dst)
    print(f"Native dependencies: {len(known)}. Host graphics: {sorted(n for n in known if HOST.match(n))}")


def licenses(usr, origins):
    """Preserve the installed notices and record exact binary and source RPM names."""
    packages = {}
    unknown = {str(path) for path in origins}
    dirs = {str(path.parent) + "/" for path in origins}
    ts = rpm.TransactionSet()
    # Read each package transaction header once instead of performing thousands
    # of slow queries for common Python filenames such as __init__.py.
    for header in ts.dbMatch():
        if not header["dirnames"] or dirs.isdisjoint(header["dirnames"]):
            continue
        owned = unknown.intersection(header["filenames"])
        if not owned:
            continue
        unknown.difference_update(owned)
        name = header["name"]
        binary = f"{name}-{header['version']}-{header['release']}.{header['arch']}"
        origin = re.fullmatch(r"obs://build.opensuse.org/([^/]+)/[^/]+/([0-9a-f]{32})-(.+)",
                              header["disturl"] or "")
        source = ""
        if origin:
            project, revision, package = origin.groups()
            source = f"https://api.opensuse.org/public/source/{project}/{package}?rev={revision}"
        packages[binary] = (binary, header["sourcerpm"], header["license"],
                            header["url"] or "", source)
    if unknown:
        raise RuntimeError(f"Unowned system files ({len(unknown)}): {sorted(unknown)[:10]}")
    notices = usr / "share/licenses"
    sources = {p[1] for p in packages.values()}
    # A multi-library source package often installs its license in just one subpackage.
    for h in ts.dbMatch():
        if h["sourcerpm"] in sources:
            folder = Path("/usr/share/licenses") / h["name"]
            if folder.is_dir():
                shutil.copytree(folder, notices / folder.name, dirs_exist_ok=True)
    with (notices / "packages.tsv").open("w") as stream:
        print("RPM\tSource RPM\tLicense\tUpstream\tBuild sources", file=stream)
        for key in sorted(packages):
            print(*packages[key], sep="\t", file=stream)
    print(f"Recorded {len(packages)} system packages from {len(sources)} sources")
    for repo, files in [("FreeCAD", ["LICENSE"]), ("OCCT", ["LICENSE_LGPL_21.txt", "OCCT_LGPL_EXCEPTION.txt"])]:
        for name in files:
            copy(ROOT / repo / name, notices / repo / name)
    for project in ("coin", "pivy", "OndselSolver", "GSL"):
        folder = ROOT / "FreeCAD/src/3rdParty" / project
        for path in folder.glob("*"):
            if path.name.lower().startswith(("licen", "copying")) and path.is_file():
                copy(path, notices / project / path.name)
    for repo in ["FreeCAD", "OCCT"]:
        rev = run("git", "-C", ROOT / repo, "rev-parse", "HEAD").strip()
        (notices / repo / "source.txt").write_text(f"https://github.com/kevinsmia1939/{repo}/tree/{rev}\n")
    copy(ROOT / "LICENSE", notices / "implicit-FreeCAD/LICENSE")
    copy(TOOLS / "NOTICE", notices / "implicit-FreeCAD/NOTICE")
    copy(ROOT / "build-appimage/tools/type2-runtime-license", notices / "AppImage/LICENSE")


def module_paths(usr):
    # ImplicitOCCT checks the canonical module paths before loading into
    # Part's process. Keep a single file per library, including for DT_NEEDED.
    for folder, modules in {
        "Part": ("Part", "PartGui"),
        "Implicit": ("Implicit", "ImplicitGui", "_ImplicitOCCT", "libImplicitNativeWork"),
    }.items():
        for name in modules:
            path = usr / "lib64" / (name + ".so")
            dest = usr / "Mod" / folder / path.name
            path.rename(dest)
            path.symlink_to(os.path.relpath(dest, path.parent))


def map_source_paths(usr):
    """Redact __FILE__ strings in already compiled, stripped development builds."""
    # Keep offsets intact, including those of suffix strings shared by the
    # linker. Refuse unexpected section types and non-source paths. This only
    # touches fresh AppDir copies, never the build tree or installed binaries.
    prefix = os.fsencode(ROOT) + b"/"
    stem = b"/usr/src/implicit-FreeCAD/" if len(prefix) >= 32 else b"/src/"
    revision = run("git", "-C", ROOT / "FreeCAD", "rev-parse", "HEAD").strip().encode()
    replacement = (stem + revision)[:len(prefix) - 1].ljust(len(prefix) - 1, b"_") + b"/"
    pattern = re.compile(re.escape(prefix))
    count = 0
    for path in usr.rglob("*"):
        if not elf(path):
            continue
        with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
            if data.find(prefix) < 0:
                continue
            section = re.search(r"\]\s+\.rodata\s+PROGBITS\s+\w+\s+(\w+)\s+(\w+)",
                                run("readelf", "-WS", path))
            if not section or path.stat().st_nlink != 1:
                raise ValueError(f"Unexpected staged binary: {path}")
            start, size = (int(value, 16) for value in section.groups())
            offsets = []
            for match in pattern.finditer(data):
                if (match.start() < start or match.end() > start + size
                        or not data[match.end():match.end()+8].startswith((b"FreeCAD/", b"OCCT/"))):
                    raise ValueError(f"Unexpected source reference in {path}")
                offsets.append(match.start())
        with path.open("r+b") as stream:
            for offset in offsets:
                stream.seek(offset)
                stream.write(replacement)
                count += 1
    print(f"Mapped {count} local diagnostic paths")


def prepare(usr):
    for path in (usr / "include", usr / "lib64/cmake", usr / "lib64/pkgconfig"):
        if path.is_dir():
            shutil.rmtree(path)
    for path in (usr / "lib64").glob("*.a"):
        path.unlink()
    for path in usr.rglob("__pycache__"):
        shutil.rmtree(path)
    for path in (usr / "Mod/BIM/InitGui.py", usr / "lib64/_ImplicitOCCT.so",
                 usr / "lib64/ImplicitGui.so", usr / "bin/FreeCADCmd", usr / "bin/FreeCAD"):
        if not path.is_file():
            raise RuntimeError(f"Full build required. Missing {path}")
    module_paths(usr)
    for name in ("SHMessage", "XSMessage", "Textures", "Shaders", "TObj", "StdResource",
                 "XSTEPResource", "XmlOcafResource"):
        shutil.copytree(ROOT / "OCCT/resources" / name, usr / "share/occt" / name)
    for path in (ROOT / "examples/gyroids").glob("*.FCStd"):
        copy(path, usr / "share/examples" / path.name)
    copy(ROOT / "docs/gyroid-tutorial.pdf", usr / "share/doc/implicit-FreeCAD/gyroid-tutorial.pdf")
    copy(TOOLS / "AppRun", usr.parent / "AppRun")
    copy(TOOLS / "webengine", usr / "libexec/webengine")
    name = "org.freecad.ImplicitFreeCAD"
    icons = usr / "share/icons/hicolor"
    copy(icons / "scalable/apps/org.freecad.FreeCAD.svg", usr.parent / f"{name}.svg")
    copy(icons / "64x64/apps/org.freecad.FreeCAD.png", usr.parent / f"{name}.png")
    (usr.parent / ".DirIcon").symlink_to(f"{name}.png")
    copy(TOOLS / f"{name}.desktop", usr.parent / f"{name}.desktop")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("appdir", type=Path)
    args = parser.parse_args()
    base = args.appdir.resolve(strict=True)
    if base.name != "AppDir" or not base.is_relative_to(ROOT / "build-appimage") or (base / "AppRun").exists():
        raise ValueError("Expected a fresh CMake install under build-appimage/.../AppDir")
    usr = base / "usr"
    origins = set()
    prepare(usr)
    pack_python(usr, origins)
    pack_qt(usr, origins)
    dependencies(usr, origins)
    licenses(usr, origins)
    subprocess.run(["cmake", "-P", TOOLS / "relocate.cmake"], cwd=base, check=True)
    map_source_paths(usr)
    for path in base.rglob("*"):
        if path.is_symlink() and (path.readlink().is_absolute() or not path.resolve(strict=True).is_relative_to(base)):
            raise ValueError(f"External symlink: {path}")
    subprocess.run(["desktop-file-validate", *base.glob("*.desktop")], check=True)


if __name__ == "__main__":
    main()
