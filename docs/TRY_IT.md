# Try the native build

Once the GUI is running, follow the [gyroid tutorial (PDF)](gyroid-tutorial.pdf)
or [open an editable example](../examples/gyroids/README.md).

## Run the Linux AppImage

Open [GitHub Releases](https://github.com/kevinsmia1939/implicit-FreeCAD/releases)
and download the newest Linux x86-64 AppImage. Open a terminal in the
download directory. Substitute the downloaded filename in the first line.
You can compare the SHA-256 printed below with the digest on GitHub.

```bash
image=implicit-FreeCAD-2027.01.01-Linux-x86_64.AppImage
sha256sum "$image"
chmod +x "$image"
"./$image"
```

In FreeCAD choose **File → New**, switch to **Implicit Modelling** and
click **Add gyroid**. Double-click **Gyroid boundary** in the tree to
open the editor. Choose **BIM** from the workbench selector for walls
and other architectural objects.

The same file includes the PDF and four example documents. Copy them
to a **new** directory with the first command below. The next two
commands are optional. Use the second to run without FUSE or the third
for the command-line application.

```bash
"./$image" --copy-examples Gyroid-examples
APPIMAGE_EXTRACT_AND_RUN=1 "./$image" --safe-mode
"./$image" --freecadcmd --console 'import FreeCAD, Part; print(FreeCAD.Version(), Part.OCC_VERSION)'
```

This development preview was tested on openSUSE Tumbleweed x86-64
with X11 and software OpenGL. Other distributions and GPU drivers still
need testing. It uses the host graphics driver, fonts and system trust
store. It includes BIM, FEM, CAM and Assembly. IFC, SHP, Netgen and PCL
are unavailable in this build. External FEM solvers are separate.
Use **File → Save As** when trying the preview on existing documents.

## Build the Linux GUI

Start at the root of a recursive checkout with the FreeCAD and OCCT
development dependencies available. The [build script](../build-full-freecad.sh)
uses CMake and Ninja. It builds the fork's OCCT toolkits first, then FreeCAD
with the default Linux workbenches including BIM. The script restores the
workbench defaults in an existing focused build, including Assembly, CAM,
FEM, Help, Reverse Engineering and Web. It uses two compile jobs and one
link job. Close this build of FreeCAD before rebuilding its libraries.
BIM requires Lark in the build interpreter and at runtime. IFC and SHP support
require IfcOpenShell and pyshp respectively.

```bash
./build-full-freecad.sh --build-only
./build-freecad-occt8/bin/FreeCAD
```

For a single build-and-launch command use `./build-full-freecad.sh`.
Start the executable directly for subsequent sessions. To try the fork
with temporary preferences and user add-ons disabled, append `--safe-mode`
to the launch command.

### Exclude BIM

Use the following commands to skip BIM and its Python dependency checks.
FEM, CAM, Assembly and the Implicit workbenches stay available.

```bash
./build-full-freecad.sh --without-bim --build-only
./build-freecad-occt8/bin/FreeCAD --disable-addon BIM
```

The launch flag also works on an existing full build. CMake can leave
old BIM files in a reused build directory. The flag prevents loading them
without deleting files or changing your preferences. For a build and
launch in one step, `./build-full-freecad.sh --without-bim` passes the
flag automatically.

### Dependencies

The full build uses Qt 6, Python, PySide, Shiboken, RapidJSON, pybind11,
VTK and MED development files. The default C++ tests need GoogleTest and
GoogleMock. Use VTK Python bindings matching the VTK libraries linked to
FEM. PyAV and Pillow enable Assembly video export. See the
[openSUSE notes](build-dependencies-opensuse.md) for the local setup.

## Package the Linux AppImage

Start in a recursive checkout with the [openSUSE prerequisites](build-dependencies-opensuse.md#appimage-packaging),
Xvfb and dbus-run-session. Close any running copy of the development build.
Choose one command per build.

```bash
# Build and test locally
./tools/release-appimage.sh

# Build, test and publish a GitHub prerelease
./tools/release-appimage.sh --publish --summary "Improved native gyroid editing and BIM workflows."
```

The wrapper initializes missing submodules, builds OCCT and FreeCAD with
BIM enabled, runs [the packager](../tools/build-appimage.sh) and checks
workbench activation, native geometry, selection, editing and a BIM wall
in a private profile. It prints a short status and keeps the full build log
under `build-appimage/logs/`. Images go to `build-appimage/output/`.
If the build is already current, `./tools/build-appimage.sh` alone packages it
without compiling, testing or publishing.

Versions use the UTC date, for example `v2027.01.01`. Append `--revision 2`
for another build that day, producing `v2027.01.01.2`. Existing files and
tags are protected. A local test followed by a publishing build on the same
day also needs a fresh revision.

Publishing requires an authenticated GitHub CLI and a clean checkout matching
the public fork's main branch. The script uploads only the AppImage to a draft,
checks the SHA-256 against GitHub and publishes the preview. GitHub still
provides its own source links. If uploading or verification fails, inspect the
draft on GitHub before retrying. Keep corresponding dependency sources
available when changing bundled libraries. The [first preview](https://github.com/kevinsmia1939/implicit-FreeCAD/releases/tag/v27.1.0-implicit.20261231)
hosts its dependency sources. Extract the image with `--appimage-extract`
to inspect `squashfs-root/usr/share/licenses/packages.tsv` and the notices.

## Check the full build

Run these commands from the repository root. The activation check opens a
separate GUI process, switches through every registered workbench and
closes the process. A temporary profile keeps the test preferences separate.

```bash
build="$PWD/build-freecad-occt8"
profile=$(mktemp -d)
export FREECAD_USER_HOME="$profile"
"$build/bin/FreeCAD" "$PWD/tools/check_workbenches.py"
"$build/bin/FreeCADCmd" -t TestArch
ctest --test-dir "$build" --output-on-failure
unset FREECAD_USER_HOME
```

On a headless host, use `QT_QPA_PLATFORM=offscreen` for activation checks.
For a check without BIM, add `--disable-addon BIM` before the workbench
script and skip `TestArch`. On a Linux desktop, `./tools/check_gpu.sh`
checks hardware rendering in the full build. It records the OpenGL
renderer and saves two views of a drilled block. Run this check on a
display with working OpenGL and leave the window visible until it closes.

## Try the integrated workbench

From the repository root, start either example in the matching OCCT 8 build.

```bash
bash tools/launch_demo.sh --native-references
```

Double-click **Editable gyroid**, change **Gyroid level** to **0.24**,
then choose **Apply** and **OK**. The second instance, measured edge
and orange cap extension update together. Try Undo and Redo, save as
FCStd and reopen. Allow time for the native checks to finish.

```bash
bash tools/launch_demo.sh --native-material
```

Select **Bore** and change **Radius** to **1.2 mm**. The final cut's
volume interval should move from about 124–128 to 117–121 mm³.
The [Stage 4 guide](stage-4-freecad-integration.md) explains how to
build these models, link a conventional cap and use the Part commands.

## Build and inspect native solids

Start the [Stage 3 gyroid](stage-3-native-solids.md) in the OCCT 8 build.

```bash
bash tools/launch_demo.sh --native-gyroid --solid
```

Select **Gyroid material** in the tree. Check **Solid Validated** and the
**Solid result** values in the Data tab. The default has one shell and one
solid. Set **Volume Tolerance** to 1 mm³ to narrow the volume interval
around 500 mm³. Set **Iso Value** to 1.42. Common now has one solid with
nine shells. Switch to Cut for eight islands. Click a face, then
right-click and choose **Select Containing Solid** to highlight
[one island](stage-4-freecad-integration.md#pick-one-solid-or-shell).
Return the level to 0 for the original topology.

Try the linked versions with `bash tools/launch_demo.sh --native-trim --solid`
or `bash tools/launch_demo.sh --native-plate --solid`. These create a
**Trimmed material** feature. Edit the linked cylinder radius or bore radius
to rebuild. To enable the same validation on an existing mixed boundary,
set **Build Solid** in the Data tab.

## Inspect the boundary

For [Stage 2 native geometry](stage-2-native-geometry.md), open the same
editable 10 mm gyroid in boundary mode.

```bash
bash tools/launch_demo.sh --native-gyroid
```

To start with an empty document, launch `./build-freecad-occt8/bin/FreeCAD`
and click **Add gyroid** in **Implicit Modelling**. The first menu entry creates
the same boundary. Select the object and change **Period** to 5 mm to see
two periods along each edge. Set **Period** to 1 mm and enable **Build Solid**
for [1,000 periods in one solid](periodic-gyroids.md). Try the
[cylinder example](implicit-modelling-workbench.md#trim-a-cylinder).
Choose **Add native gyroid solid** in the drop-down for the older, separately
validated four-object model.

To open an editable mixed example directly, run this from the repository root.

```bash
bash tools/launch_demo.sh --native-trim
```

In the tree, expand the result if needed. Set **Cylinder → Radius** to 2 mm
and switch **Native Common boundary → Operation** to **Cut**. The resulting
geometry updates from the same two inputs.

For a conventional **Part** model with two linked cuts, open the
[drilled plate](implicit-modelling-workbench.md#edit-a-drilled-plate).

```bash
bash tools/launch_demo.sh --native-plate
```

Expand **SecondCut** and **FirstCut**, then edit **FirstBore → Radius**.
Try 0.85 mm. The cut features and mixed boundary recompute in sequence.

## Earlier demonstrations

The OCCT 8 build also provides the [restricted native gyroid/Part-box intersection and subtraction](native-mixed-box.md).
The **Native gyroid/box demo** command previews planar caps
and seams, not a complete implicit surface mesh or a validated Part solid.
The **Native zero-gyroid/box demo** also exercises open contours across box edges.

On this development machine the fork is already built. From the project root:

```sh
bash tools/launch_demo.sh
```

This starts `build-freecad-implicit/bin/FreeCAD`, activates the **Native
Implicit** workbench and creates four examples. Safe mode gives the experiment
temporary preferences and isolates installed addons. The ordinary system
`FreeCAD` launcher does not contain the native module.

The separate OCCT 8.1-linked GUI now passes the targeted migration tests. To
try that build explicitly (the default launcher still uses the preserved OCCT 7
build):

```sh
bash tools/launch_demo.sh --occt8
# Live Part operands and background updates:
bash tools/launch_demo.sh --occt8 --live-part --background
```

Both launcher modes are regression-tested under Xvfb with isolated test
preferences. This is a minimal Part/Implicit development build, not an all-module
FreeCAD build. Native implicit-face Part operations/persistence remain unfinished;
choosing OCCT 8 does not turn field Boolean results into validated B-Rep solids.

In that build, **Native Implicit > OCCT in-process sphere (experimental)** creates
a genuine native field-face backed object without a worker. Its `Backend` is
`InProcess`; edit the existing sphere/plane/operation properties and recompute.
The object owns opaque native face snapshots, not a Part shape. See
[native handle/API and persistence contracts](in-process-native-faces.md).

## What to try

**OCCT gyroid-plane section (experimental)** now previews native gyroid/plane
intersection curves. Edit period, level, plane, span, tolerance and cell budget.
Unresolved cases report an error and clear old curves. It is not yet a rendered
trimmed gyroid surface or Part shape. See [contracts and commands](native-gyroid-sections.md).

New OCCT-core examples: the Native Implicit menu now also has experimental
**OCCT sphere trim/common/fuse/cut** commands. These reconstruct restricted native
sphere boundaries in an isolated OCCT 8 worker, on either tested GUI build.
Edit centres/radii, plane settings and `GeometricTolerance` (default 0.1 mm).
They are not Part solids or general gyroid Booleans. See
[build, try and limitations](native-sphere-operations.md#build-try-and-verify).

New inspection tools: select a native field in the tree, then choose **Probe
selected implicit surface** in Native Implicit and left-click a surface location
(right-click cancels). Open **View > Panels > Report view** to see mathematical
ray hits. **Inspect implicit mesh quality** reports sampled residuals and edge
topology at resolution 24. These do not create geometry or persistent selections.
See [projection and quality](native-projection-and-quality.md) for limitations
and the native `Implicit.project` Python API.

1. Select **1 - Gyroid** in the tree. In **Data**, change `Period` from 8 to 6,
   then change `IsoValue` from 0.17 to 0.4. Recompute if the document is marked
   for recompute (Edit > Refresh, or `App.ActiveDocument.recompute()` in the
   Python console). The bounded mathematical surface should update.
2. Select **3 - Sphere** and change **Data > Radius** from 6 to 4.
3. For any example, use **View > Resolution** (try 16 then 32), toggle
   `AdaptiveSampling`, and change `DisplayMode` or `SurfaceColor`. Adaptive
   sampling rounds resolution up to a power of two. Rotating the camera should
   not increase `CacheBuildCount`; changing geometry should.
4. Save as an `.FCStd` document and reopen it using the same native executable.
   Geometry and display settings should be restored.

Examples 2 and 4 use composed graphs. Their `FieldGraph` takes precedence over
the primitive `Period`, `Radius`, and `IsoValue` properties. The workbench's
sphere and gyroid commands now create editable primitives directly.

To thicken the capped band, open **View > Panels > Python console** and run:

```python
import json, Implicit
obj = App.ActiveDocument.getObject("GyroidBand")
graph = json.loads(obj.FieldGraph)
graph["root"]["left"]["halfWidth"] = 0.45
Implicit.setFieldGraph(obj, json.dumps(graph))
App.ActiveDocument.recompute()
```

Band width is a dimensionless level-set parameter for the gyroid; it does not
specify uniform physical wall thickness.

For Boolean commands, select two native fields or single-solid Part features,
then choose union/intersection/difference in Native Implicit. Results have live
`Left`/`Right` links; source edits propagate on recompute. Differing placements
and inside conventions are supported. The demo examples are spaced apart, so
move two spheres into overlap for a visibly interesting Boolean result.

The **Live B-Rep field** command takes one single-solid Part object. The native
Part/OCCT bridge is required. Build it with the existing configured dependencies:

```sh
cmake --build build-freecad-implicit --target Part PartGui PartScripts Implicit ImplicitGui --parallel 2
```

Recompute after changing the Part source's dimensions or placement. Mixed
results are still implicit fields, not Part solids. STEP export and native OCCT
implicit-face Booleans are still planned. Restart an already-open development
GUI after rebuilding; an existing process does not load the new implementation.

To try a prepared live workflow after building Part/PartGui:

```sh
bash tools/launch_demo.sh --live-part
```

Only the mixed result is visible. Edit `Band.Amount` (dimensionless),
`Gyroid.Period`, or the hidden Part box's dimensions/Placement, then recompute.
The result follows those inputs. You can inspect `Left`/`Right` in Data and save
the document with all dependencies intact.

To opt into background extraction for subsequent edits:

```sh
bash tools/launch_demo.sh --live-part --background
```

Or enable **View > Meshing > BackgroundMeshing** on an existing native field.
`Meshing` and `MeshStatus` report pending work; set `CancelMeshing` to true to
cancel it. The initial demo model is built synchronously, then the flag enables
background updates. Part recompute, field snapshots and Coin upload still run on
the GUI thread. See [background meshing](background-meshing.md) for the precise
ownership, scheduling and limitation contracts.

## Automated checks

```sh
python3 tools/with_xvfb.py ctest --test-dir build --output-on-failure
```

The GUI regression exits automatically; the interactive demo stays open.
