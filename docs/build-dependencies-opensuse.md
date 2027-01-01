# FreeCAD core-build dependency audit: openSUSE Tumbleweed

## Standard Linux workbenches including BIM

Use the [full build instructions](TRY_IT.md#build-the-linux-gui) for the
current fork. The earlier minimal configurations below deliberately
omit several workbenches. The standard build keeps FEM enabled. The
Linux defaults leave optional Netgen and PCL support disabled.
To build without BIM and skip its Lark, IfcOpenShell and pyshp checks,
use [`--without-bim`](TRY_IT.md#exclude-bim).

The local configuration uses the following dependencies in addition to
the basic Qt 6, Python, Coin and OCCT stack.

- FEM and MeshPart use the bundled SMESH, VTK 9.7.1 and MEDFile 5.0.0.
  The MED CMake targets also reference the Fortran wrapper. Check that
  `libmedfwrap` is present even when compiling only C++.
- CAM and FlatMesh use pybind11. Assembly uses the OndselSolver submodule.
  Initialize the nested FreeCAD submodules on a new clone.
- The default developer tests link GoogleTest and GoogleMock. The local
  system provided only GoogleTest. Both libraries were built together
  from v1.18.0 under the ignored build directory. CMake caches their
  combined include directory in `GTEST_INCLUDE_DIR` and their four static
  libraries in `GTEST_LIBRARY`, `GTEST_MAIN_LIBRARY`, `GMOCK_LIBRARY`
  and `GMOCK_MAIN_LIBRARY`.
- The existing SpaceMouse runtime is libspnav 1.2. The local build
  uses matching v1.2 headers, including the configured `spnav_config.h`.
  The cache entries are `SPNAV_INCLUDE_DIR` and `SPNAV_LIBRARY`.
- The local Python user site contains VTK 9.3.1. The build's `Ext`
  directory points to the system `vtkmodules` and `vtk.py` for 9.7.1.
  A local PyAV 19.1.0 build against FFmpeg 9.1 is also available there.
  These links apply only to this build. A machine with matching development
  files and Python modules can use ordinary CMake discovery.

The build script never installs packages. Caches, test runs, locally
compiled dependencies and the `Ext` links are machine-specific and stay
out of Git. Recreate local dependencies and reconfigure if you move or
remove the build directories.

## AppImage packaging

The [packager](../tools/build-appimage.sh) targets the x86-64 Tumbleweed
layout with Python 3.13, Qt 6 and the standard `/usr/local` CMake prefix.
It needs Bash, CMake, Git, curl, the GNU core utilities, binutils
(`readelf`), `desktop-file-validate`, the system Python RPM bindings and
the Qt WebEngine helper, resources and translations. The Python package
and Qt plug-in lists are in [stage.py](../tools/appimage/stage.py).
Lark and PyAV may come from the system or the local build trees described
above. The packager reads the system RPM database and excludes user
site-packages.

Keep the matching OCCT 8 libraries under `build-occt-implicit/lin64/gcc/lib`.
The build copies their resources from `OCCT/resources`. It includes a
private Linux loader for the glibc used by the fork. The system graphics
driver, libdrm and libgbm stay on the host. A fresh packaging run downloads
the pinned AppImage tools to `build-appimage/tools`. Once those files have
passed the checksums in the script they can be reused offline. A checksum
error requires inspecting the version and origin of the replacement before
updating the pins.

Follow the [package and test instructions](TRY_IT.md#package-the-linux-appimage).
The image includes a source revision for each native fork, the installed
third-party notices and a table of packages and build service revisions.

## OCCT 8 migration addition (2026-10-15)

The existing OCCT 7 FreeCAD build still needs no new packages for the native
field/section work. The user installed and confirmed
`rapidjson-devel-1.1.0+git20211015.4d6cb081-2.3.x86_64`; the package and
`/usr/include/rapidjson/rapidjson.h` were verified. Reconfiguration with
`USE_RAPIDJSON=ON` succeeds and includes `TKDEGLTF`, which FreeCAD requires.
The required OCCT toolkit build completed all 5,202 steps with exit code zero,
and strict FreeCAD dependency preflight passes. Separate FreeCAD configuration
in `build-freecad-occt8` also succeeds; command-line/Part/Implicit and bundled
Pivy/Coin targets build and the separate migration suite passes, including
actual loaded-library audits in both Cmd and GUI. OCCT's install-only alias
headers are taken from the selected source manifest; no OCCT 7 headers are used
in that build. The targeted GUI build and synchronous/background/worker GUI
tests also pass. No package installation or system-library replacement was performed by
the agent. Other requested OCCT modules configure using existing dependencies,
including FreeType 2.14.3. This is targeted Part/Implicit validation, not the
complete upstream FreeCAD/OCCT test suites or all workbenches; see
[strict migration preflight and remaining gates](native-gyroid-sections.md#occt-8-migration-dependency-gate).

The following in-process native-face increment also needs no new dependencies.
In the explicit OCCT 8 configuration, building `Implicit` additionally builds
the small `_ImplicitOCCT` extension. The OCCT 7 compatibility configuration does
not build or load it; only its guarded Python facade is copied with scripts.
See [native API/build/verification](in-process-native-faces.md) for current
20-entry migration and 25-entry compatibility suites.

## Original working-build audit

Initial audit and latest verification: 2026-10-14. The package checklist below
records what was missing before the user installed dependencies. Configuration
and the `Implicit` and `FreeCADMainCmd` targets now build successfully; no
additional packages are needed for the current native extraction work. The
fork's GUI executable and native view provider now build and pass the isolated
GUI regression test. The combined root suite passes 10/10 tests.

The FreeCAD tree is based on 27.1.0-dev at `d732e2f13a`, with project changes on
`feature/native-implicit`. It requires Qt 6
and defaults to bundled Coin/Pivy, PyCXX, Clipper2, and several other third-party
components. The host has GCC 16.2.1, CMake 4.4.3, Ninja 1.13.2, Python 3.13
development headers, Boost, OCCT 7.9.3 development files, Qt 6 base development
files, ICU, Eigen, yaml-cpp, zlib, zstd, FreeType, Fontconfig, OpenGL/X11
development files, SWIG, and all checked-out submodules.

The official FreeCAD Linux compilation guide lists openSUSE package names, but
its Tumbleweed section still describes the older Qt 5 stack. The checked-out
source is authoritative for this tree and explicitly calls `find_package(Qt6)`.

## Initially missing packages (subsequently installed by the user)

- `libxerces-c-devel`
- `qt6-svg-devel`
- `qt6-tools-devel`
- `python313-pyside6-devel`
- `python313-shiboken6-devel`

Historical installation command (already completed; do not rerun unnecessarily):

```sh
sudo zypper install \
  libxerces-c-devel \
  qt6-svg-devel \
  qt6-tools-devel \
  python313-pyside6-devel \
  python313-shiboken6-devel
```

`qt6-tools-devel` supplies the UiTools and LinguistTools components required by
the current CMake setup. The Python development packages provide the CMake
metadata and headers absent from the installed runtime-only PySide6/Shiboken6
packages.

## Deliberately disabled optional dependencies

A first in-tree `Implicit` module needs App, Gui, Part, OCCT, and the bundled
Coin/Pivy stack. It does not need FEM, SMESH, CAM, Assembly, BIM, Netgen, VTK,
MED, PCL, or developer-wide GoogleTest targets. Disabling those subsystems keeps
the first build focused and avoids installing these currently missing optional
packages:

- `vtk-devel`, `libmed-devel`, `netgen-devel` and MPI/HDF5 variants for FEM/SMESH;
- `python313-pybind11-devel` for CAM/FlatMesh paths;
- `python313-lark` and optional IFC runtime support for BIM;
- `libspnav-devel`, avoided with 3Dconnexion legacy support disabled;
- `doxygen`, required only for generated documentation;
- optional PCL/OpenCV/ODE packages.

## Reproduce the native configuration

Dependency installation and the native build were authorized. The native module
is implemented; configure out of tree with Ninja and constrained job pools:

```sh
cmake -S FreeCAD -B build-freecad-implicit -G Ninja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DBUILD_GUI=ON \
  -DBUILD_IMPLICIT=ON \
  -DIMPLICIT_OCCT_SOURCE_DIR="$PWD/OCCT" \
  -DBUILD_PART=ON \
  -DBUILD_PART_DESIGN=OFF \
  -DBUILD_FEM=OFF \
  -DBUILD_MESH_PART=OFF \
  -DBUILD_FLAT_MESH=OFF \
  -DBUILD_CAM=OFF \
  -DBUILD_ASSEMBLY=OFF \
  -DBUILD_BIM=OFF \
  -DBUILD_POINTS=OFF \
  -DBUILD_OPENSCAD=OFF \
  -DBUILD_TECHDRAW=OFF \
  -DBUILD_WEB=OFF \
  -DBUILD_HELP=OFF \
  -DBUILD_DRAFT=OFF \
  -DBUILD_IMPORT=OFF \
  -DBUILD_INSPECTION=OFF \
  -DBUILD_JTREADER=OFF \
  -DBUILD_REVERSEENGINEERING=OFF \
  -DBUILD_SPREADSHEET=OFF \
  -DENABLE_DEVELOPER_TESTS=OFF \
  -DFREECAD_USE_3DCONNEXION_LEGACY=OFF \
  -DFREECAD_PARALLEL_COMPILE_JOBS=2 \
  -DFREECAD_PARALLEL_LINK_JOBS=1
```

Build only the needed targets and run the module smoke tests:

```sh
cmake --build build-freecad-implicit --target Implicit ImplicitScripts FreeCADMainCmd pivy --parallel 2
./build-freecad-implicit/bin/FreeCADCmd FreeCAD/src/Mod/Implicit/Tests/native_smoke.py
./build-freecad-implicit/bin/FreeCADCmd FreeCAD/src/Mod/Implicit/Tests/mesh_smoke.py
# Build the fork's GUI and provider when GUI verification is needed:
cmake --build build-freecad-implicit --target ImplicitGui FreeCADMain FreeCADGui_Resources Stylesheets_data --parallel 2
```

This configuration uses GCC 16.2.1, Python 3.13.15, Qt/PySide/Shiboken 6.11.2,
installed OCCT 7.9.3, bundled Coin 4.0.10, Pivy 0.6.11 and PyCXX 7.1.11.
`BUILD_GUI=ON` configures GUI dependencies but building the targets above does
not build the complete GUI. Installed FreeCAD was used for the earlier addon GUI
test. `IMPLICIT_OCCT_SOURCE_DIR` compiles only the fork's new signed-distance
extension with installed OCCT headers/libraries. This does not rebuild all OCCT
toolkits or replace system libraries. Only the new header is staged to avoid an
8.1-source/7.9-library ABI mismatch. No new dependencies are needed for these
increments; Xvfb is already available for isolated GUI testing.

In a fresh `BUILD_GUI=ON` build with bundled Coin/Pivy, build `pivy` even before
command-line smoke tests: startup checks the bundled package location and
rejects system Pivy when the bundled package has not been built. A printed
smoke-test success marker does not override a startup traceback. This builds
bundled sources; it does not install a package or require a complete FreeCAD GUI.

The host has about 44 GiB disk free and roughly 1.3 GiB readily available RAM
plus swap at the latest check. Keep two compile jobs and one link job.
Configuration may reveal another dependency on a different host; report it
instead of installing anything automatically. See [`HANDOFF.md`](HANDOFF.md) for
the full continuation context and unified CTest invocation.

## OCCT 8 source compatibility check

The new OCCT translation unit was compiled against the fork's own headers in a
separate ignored build. Its runtime tests use the installed 7.9.3 compatibility
build described above. To repeat the source-only check without building all
OCCT toolkit dependencies:

```sh
cmake -S OCCT -B build-occt-implicit -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_MODULE_Visualization=OFF \
  -DBUILD_MODULE_ApplicationFramework=OFF \
  -DBUILD_MODULE_DataExchange=OFF \
  -DBUILD_MODULE_Draw=OFF \
  -DUSE_FREETYPE=OFF -DUSE_TBB=OFF
cmake --build build-occt-implicit --parallel 1 \
  --target src/ModelingAlgorithms/TKTopAlgo/CMakeFiles/TKTopAlgo.dir/BRepClass3d/BRepClass3d_SignedDistance.cxx.o
```

GoogleTest 1.18 is available on this host; the umbrella build also runs the new
OCCT GoogleTest source when found. This does not enable the full FreeCAD or OCCT
developer-test suite.

Official references:

- [FreeCAD compile-on-Linux guide](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Compile_on_Linux.md)
- [FreeCAD third-party libraries](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Third_Party_Libraries.md)
- [Current FreeCAD CMake build options](https://github.com/FreeCAD/FreeCAD/blob/main/cMake/FreeCAD_Helpers/InitializeFreeCADBuildOptions.cmake)

