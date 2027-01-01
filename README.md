# implicit-FreeCAD

An experimental **FreeCAD fork for implicit modelling**, working toward native
field-based workflows, lattices, and mixed implicit/B-Rep operations. The
long-term target is an nTop-class implicit modelling system.

**[Download the Linux x86-64 AppImage](https://github.com/kevinsmia1939/implicit-FreeCAD/releases/download/v27.1.0-implicit.20261231/implicit-FreeCAD-27.1.0-20261231-Linux-x86_64.AppImage)**
or read the [preview release notes](https://github.com/kevinsmia1939/implicit-FreeCAD/releases/tag/v27.1.0-implicit.20261231).
This build includes BIM, FEM and the fork's OCCT 8.1 geometry kernel.
IFC and SHP support are unavailable in this preview.

[Run the AppImage](docs/TRY_IT.md#run-the-linux-appimage) or start
`build-freecad-occt8/bin/FreeCAD` from a local build. Choose the
[Implicit Modelling workbench](docs/implicit-modelling-workbench.md) and click
**Add gyroid**. One editable 10 × 10 × 10 mm boundary appears in the tree.
Select its faces, edges and vertices or edit the dimensions, period and level.
The same menu offers the separate, restricted four-object solid workflow and
the field-only preview.

[Download the illustrated tutorial (PDF)](docs/gyroid-tutorial.pdf) or
[follow the first steps online](docs/first-gyroid.md). The tutorial covers
one editable gyroid, 1,000 and 8,000 units in the same 10 mm cube,
and how to extrude a flat gyroid face with Part. You can also
[open the four example models](examples/gyroids/README.md).

To [build 1,000 periods in one solid](docs/periodic-gyroids.md), keep the
10 mm cube, set **Period** to **1 mm** and enable **Build solid**. At the
default level and 0.1 mm target, **0.5 mm** gives **8,000 periods**.
On the [test workstation](docs/periodic-gyroids.md#gui-latency), **Apply**
displayed the validated preview in 1.08 s for 1,000 periods and 2.09 s
for 8,000. Click **OK** to make its faces, edges and vertices selectable.

For a local Linux build with the [standard workbenches](docs/TRY_IT.md#build-the-linux-gui),
run `./build-full-freecad.sh --build-only`. Omit `--build-only` to launch the
GUI when compilation succeeds.

| Editable gyroid | Common with a cylinder |
| --- | --- |
| ![One period in a 10 mm cube](docs/images/stage2-gyroid.png) | ![Retained gyroid inside a 3 mm radius cylinder](docs/images/stage2-cylinder.png) |

| Open an editable model in the OCCT 8 build | Command from the repository root |
| --- | --- |
| One 10 mm gyroid | `bash tools/launch_demo.sh --native-gyroid` |
| Gyroid trimmed by a cylinder | `bash tools/launch_demo.sh --native-trim` |
| [Plate with two editable bores](docs/implicit-modelling-workbench.md#edit-a-drilled-plate) | `bash tools/launch_demo.sh --native-plate` |

Append **`--solid`** to any of these commands to build
[validated native solids](docs/stage-3-native-solids.md). To try it from
the workbench, set **Build Solid** on the editable gyroid or check **Build
solid** when creating a linked trim. Check **Solid Validated**, the solid
and shell counts, and the material volume interval in the Data tab. The
default 10 mm gyroid has one solid and encloses 500 mm³ of material.

Change **Operation** to **Cut** to swap sides. At **Iso Value** 1.42, Cut
gives eight separate solids and Common gives one solid with eight cavities.
[Try both cases](docs/stage-3-native-solids.md#eight-islands-or-eight-cavities).
To [select one island](docs/stage-4-freecad-integration.md#pick-one-solid-or-shell),
click its face and right-click **Select Containing Solid** in Implicit Modelling.

[Stage 2 native geometry](docs/stage-2-native-geometry.md) adds Common and
solid-first Cut between a field and supported conventional solids, including
cylinders, spheres, frusta and drilled plates. The kernel retains the equations
and shared OCCT topology. A disposable display uses adaptive subdivision,
analytic normals and a 0.1 mm geometric error budget. See the
[build and test commands](docs/stage-2-native-geometry.md#rebuild-and-verify)
and [acceptance criteria](docs/stage-4-acceptance.md#stage-4-verification).
The matched kernel supports field-aware classification of whole results
and individual solids. General Part operations on these results and
exchange formats remain outside the supported interface.

## Stage 4 in FreeCAD

Double-click an editable native feature to preview changes. Choose **OK**
to apply the edit in one undo step. Save as FCStd to retain the field,
linked operands and shared topology. Reopening checks the graph against
the live inputs before making it available.

| Follow an edge and extrude a cap | Drill a native gyroid |
| --- | --- |
| ![A rotated link, a measured native edge and an orange Part extension](docs/images/stage4-references.png) | ![A gyroid clipped to a cylinder and drilled along its axis](docs/images/stage4-drilled.png) |
| `bash tools/launch_demo.sh --native-references` | `bash tools/launch_demo.sh --native-material` |
| Change **Editable gyroid → Iso Value** from 0.23 to 0.24. Watch both instances and the edge length. | Change **Bore → Radius** from 1 to 1.2 mm. Check the new volume interval and try Undo. |

The [Stage 4 guide](docs/stage-4-freecad-integration.md) covers mapped
references, Draft snaps, Measure, Part, Mesh, nested containers, links
and the supported combinations of Common, Cut and Fuse. Unsupported
uses have explicit limits in the [consumer table](docs/stage-4-freecad-integration.md#selections-and-consumers).

## Earlier boundary and solid workflows

The [earlier gyroid/Part-box boundaries](docs/native-mixed-box.md) support
intersection/subtraction, shared box-edge roots and trim wires, planar caps and live
FreeCAD recipes. An opt-in [trim-conforming surface candidate](docs/native-conforming-preview.md)
now joins the implicit mesh to shared cap/seam nodes, with a separate
[exact mesh contact audit](docs/native-mesh-contact-audit.md) and
[whole-domain clipped proximity checks](docs/native-clipped-coverage.md).
Mesh-independent [field-box regularity checks](docs/native-box-regularity.md)
now cover volume/face/edge/corner strata. A separate
[stored trim-graph correspondence check](docs/native-trim-correspondence.md)
compares shared topology and full seam/p-curve geometry with fresh reference traces.
A [whole-box topology witness](docs/native-box-topology.md) now checks a numerical
field-to-nodal-linear homotopy and reports reference components/boundary loops.
A [closed region reference](docs/native-region-topology.md) adds shared planar
caps and groups boundary shells by retained material connectivity.
[Stored cap attachment](docs/native-cap-attachment.md) now maps conventional cap
regions to that reference using common retained points beyond seam uncertainty.
[Dual-cap trim attachment](docs/native-trim-attachment.md) now identifies contour
arcs and matches complete directed native/reference trim wires.
[Genuine native shells](docs/native-shells.md) now use exact field-backed faces,
checked component splitting and native manifold topology checks. Shell
construction alone does not establish geometric/solid validity or Part compatibility.
An explicit [restricted native-solid factory](docs/native-solids.md) now adds
whole-cap/edge/vertex tolerance checks before constructing actual material-region
solids. Its numerical implicit-aware validation does not qualify generic Part
consumers or curved operands.
An [explicit native solid topology codec](docs/native-solid-topology-io.md) now
preserves those actual result solids without recipe rebuilding; restored results
remain unverified. A [dedicated solid property](docs/native-solid-property.md)
now supplies FCStd topology and native subelements. The
[live native-solid workflow](docs/live-native-solids.md) adds source-driven
recompute and component-aware rendering and picking. The four-object
**Add native gyroid solid** command remains available in the gyroid menu.
The [native-solid task editor](docs/native-solid-editor.md) now adds staged build
controls/shared-source operation, independent geometry depth, rollback and failure
recovery. Primitive period/level and box dimensions can be staged with shared
native-result updates and preserved source expressions. It preserves legacy
documents and supports the shifted 20-mm fixture at 0.1 mm. The native-solid
creation command now offers tolerance, depth and work settings before the first
build, with atomic failure/retry. Its [background build path](docs/native-solid-jobs.md)
keeps Cancel available and rejects stale results. Editor Apply/OK now batch
affected native-solid builds in the background too. Newly
[GUI-created boundaries and solids](docs/native-gui-creation.md) enable
background property recompute by default. Legacy documents and synchronous
factories retain their policies; they can opt into [background recompute](docs/native-solid-recompute.md), with
transaction guards and undo/redo cancellation. Surface regeneration runs in cancellable
background jobs with stale-result guards and guarded scene upload; checked mode
remains opt-in. General placed/curved
operands remain unfinished.
The [boundary preparation worker](docs/native-boundary-jobs.md) now supports private,
cancellable source tracing. [GUI source recompute](docs/native-source-recompute.md)
can now opt into a guarded source-to-solid pipeline. Both
[task editors](docs/native-task-sources.md) stage source and solid work in the
background. Everyday native-solid primitive exposure and broader inputs remain subsequent work.
Its [default corner identities and local material cones](docs/native-corner-germs.md)
now have checked kernel queries. The [lattice-node plane tracer](docs/lattice-plane-sections.md)
resolves all six default cube faces, retaining isolated point contacts separately.
The later [corner-aware native-solid pipeline](docs/native-corner-solids.md)
now constructs and persists actual restricted default-gyroid solids at 0.1 mm,
with [opt-in live rendering/selection](docs/native-corner-mesh.md) and
[corner-aware clipped proximity](docs/native-corner-coverage.md).
An optional [checked display mode](docs/native-checked-display.md) checks the
actual binary32 upload buffers for two-way proximity and exact triangle contacts.
It is source-local numerical evidence, not native-solid/world-rendering validation;
the four-object solid workflow keeps that qualification separate.
For supported mixed inputs, the [Stage 3 builder](docs/stage-3-native-solids.md)
qualifies material directly from a fresh native trim. The current [FreeCAD
integration](docs/stage-4-freecad-integration.md) uses that path.

## Repository layout

The root coordinates the two source trees, end-to-end tests, examples and
build tools. It also contains the standalone geometry engine and prototype addon.

| Source | Where to start |
| --- | --- |
| FreeCAD on [`feature/native-implicit`](https://github.com/kevinsmia1939/FreeCAD/tree/feature/native-implicit) | [Implicit module](FreeCAD/src/Mod/Implicit) for the workbench, document features, background jobs and native bindings |
| OCCT on [`feature/implicit-distance`](https://github.com/kevinsmia1939/OCCT/tree/feature/implicit-distance) | [Mixed trim](OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitTrim.hxx) for shared geometry and [material builder](OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBody.hxx) for solids and classification |
| Integration tests | [FreeCAD with OCCT 8](tests/freecad_occt8) and the [OCCT test harness](tests/occt_native_faces) |

The matched OCCT 8.1 build uses [in-process native faces](docs/in-process-native-faces.md).
The earlier [sphere worker](docs/native-sphere-operations.md) and
[gyroid-plane sections](docs/native-gyroid-sections.md) have separate interfaces.
The compatibility build uses installed OCCT 7.9.3 for field graphs and
signed-distance queries.

**Continuing development? Start with [the handoff](docs/HANDOFF.md).** It records
completed work, source locations, exact build/test commands, tools, known gaps,
and the next implementation milestones. [AGENTS.md](AGENTS.md) provides a short
entry point for coding agents.

See [the architecture report](docs/architecture.md) for the OCCT findings and
[the roadmap](docs/roadmap.md) for the proposed progression toward interoperable
CAD operations. [Development-stage acceptance gates](docs/DEVELOPMENT_STAGES.md)
distinguish delivered prototypes from unfinished production/kernel work.
The [core integration plan](docs/core-integration-plan.md)
defines which FreeCAD and OCCT seams must change for an nTop-class target.
The [native field-graph documentation](docs/native-field-graph.md) describes the
current persistence schema and Python API. The
[openSUSE dependency audit](docs/build-dependencies-opensuse.md) records the
packages used for the in-tree FreeCAD module build.

## Clone

Clone recursively so the pinned FreeCAD and OCCT source revisions are checked
out with the standalone project:

```sh
git clone --recurse-submodules https://github.com/kevinsmia1939/implicit-FreeCAD.git
cd implicit-FreeCAD
```

The FreeCAD submodule tracks `feature/native-implicit` in
`kevinsmia1939/FreeCAD`; OCCT tracks `feature/implicit-distance` in
`kevinsmia1939/OCCT`. See [current implementation progress](docs/PROGRESS.md)
for the core changes and remaining milestones.

## Build and test

For the editable gyroid, mixed trimming and native solids, follow the
[matched OCCT 8 build](docs/stage-2-native-geometry.md#rebuild-and-verify)
and the [Stage 3 checks](docs/stage-3-native-solids.md#rebuild-and-verify).

See [the hands-on guide](docs/TRY_IT.md) for editable examples, display
settings, save/reload and current limitations. The earlier field-graph demo
runs with `bash tools/launch_demo.sh` on OCCT 7.9 or
`bash tools/launch_demo.sh --occt8` on OCCT 8.1.

The standalone component has no dependency on OCCT or FreeCAD:

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

When `FreeCADCmd` is installed, CMake automatically adds the FCStd
create/recompute/save/reload smoke test. To run the GUI/Coin integration test on
a desktop session:

```sh
FreeCAD -P "$PWD/addon" tests/freecad_gui_smoke.py
```

Run the benchmark with the number of grid cells sampled per gyroid unit cell:

```sh
./build/implicit_benchmark 6
```

It emits CSV for 1, 3, 5, and 10 unit cells. Runtime and memory grow with the
sample grid volume. The extractor currently emits a deliberately simple triangle
soup, so its reported memory is an upper-bound baseline for later indexed/cached
implementations. The latest captured run is in `benchmark/results.csv`.

## Prototype FreeCAD addon

The native workbench above is built into the fork. The following installation
steps apply only to the earlier gyroid preview.

Copy or symlink `addon/ImplicitGyroid` into the user's FreeCAD `Mod` directory,
restart FreeCAD, select the **Implicit Geometry** workbench, and run
**Implicit Gyroid**. The saved document retains the equation parameters,
finite domain, placement, resolution, color, and display mode. On reload the
addon recomputes the visualization cache.

The addon exposes:

- `Period` and dimensionless `Level` equation parameters;
- `LengthX`, `LengthY`, and `LengthZ` finite-domain dimensions;
- `Placement` for position and orientation;
- `Resolution` for the display quality/performance tradeoff;
- `SurfaceColor` and Shaded, Wireframe, and Flat Lines display modes.

Changing geometry properties marks the feature for recompute. Camera motion does
not recompute geometry. Coin coordinate, normal, and index nodes are allocated
once and their field buffers are updated after recompute.

## Native FreeCAD module

Enable `BUILD_IMPLICIT=ON` and use the [matched build](docs/stage-2-native-geometry.md#rebuild-and-verify)
for native trimming and solid validation. The **Implicit Modelling** workbench
exposes the editable gyroid and mixed Common and Cut. Its mixed results
keep the field and the conventional supports, with a separate adaptive
display. See the [solid API and examples](docs/stage-3-native-solids.md#query-a-solid).

The same module also provides the earlier field-graph tools.

- native `Implicit::Field`, `Implicit::Shape`, and `Implicit::Feature` types;
- sphere and gyroid primitives;
- box signed-distance and field-band nodes for bounded gyroid regions;
- constant/linear [scalar controls](docs/scalar-controls.md), spatially varying
  level-set bands and smooth field unions;
- union, intersection, difference, translation, and offset field nodes;
- versioned JSON field-graph persistence in `.FCStd` documents;
- Python evaluation, gradient, classification, graph validation, and graph
  getter/setter APIs;
- native ray queries and local stationary projection, with explicit numerical
  diagnostics; [viewport field probes and sampled mesh-quality inspection](docs/native-projection-and-quality.md);
- [field-bound-controlled extraction](docs/controlled-extraction.md) with explicit
  refinement limits, and an [experimental local B-spline face bridge](docs/local-patch-bridge.md);
- indexed C++ surface extraction for native field graphs, exposed through
  `Implicit.tessellate(feature, resolution)`;
- conservative octree sampling through `Implicit.tessellateAdaptive`, plus
  scalar batch evaluation and compiled-graph caching;
- a native C++ view provider with retained Coin buffers and display properties;
- opt-in [background viewport meshing](docs/background-meshing.md), with bounded
  jobs, cancellation and stale-result suppression;
- a Native Implicit workbench with editable primitives, bands and live linked Booleans;
- optional live Part inputs, B-Rep signed-distance snapshots and mixed field
  composition using the OCCT fork extension;
- placement-aware document dependencies and cancellable Python extraction
  that releases the interpreter lock;
- `FreeCADCmd` smoke tests covering numerical behavior, mesh connectivity,
  orientation, clipping, input validation, and save/reload.

The uniform field-graph extractor returns local-coordinate vertices, normals
and triangles. It shares edge vertices and refines field roots. See
[the extraction API](docs/native-field-graph.md#surface-extraction) for the
contract, limits and examples. These field graphs have a wider choice of
operations than the [supported inputs for native solids](docs/stage-2-native-geometry.md#what-the-boundary-represents).

## Environment observed

- openSUSE Tumbleweed, Linux x86-64
- GCC 16.2.1, CMake 4.5.1, Ninja 1.13.2 and Python 3.13.18
- FreeCAD 27.1.0 development build with GUI, Part, Draft and Implicit enabled
- OCCT 8.1 development sources and a separate installed 7.9.3 development package

Run `git submodule status` for the base revisions. Check the
[handoff](docs/HANDOFF.md) for any local changes needed beyond those revisions.

The [matched build](docs/stage-2-native-geometry.md#rebuild-and-verify) links
the OCCT 8.1 fork, FreeCADCmd and FreeCAD GUI together. The separate 7.9.3
configuration uses isolated extension headers for compatibility tests.
The standalone library has no FreeCAD runtime dependency.

## Current limitations

The OCCT fork now includes an experimental [native implicit-face foundation](docs/occt-native-faces.md),
tested separately against OCCT 8.1 at a [0.1 mm geometric tolerance target](docs/accuracy-policy.md).
The preserved OCCT 7.9 build uses field composition or an isolated worker.
The [Stage 2 boundary contract](docs/stage-2-native-geometry.md) covers
specific analytic carriers and regular intersections. It rejects unsupported
surfaces, unresolved contacts and exhausted work budgets. The optional
[Stage 3 solid check](docs/stage-3-native-solids.md#how-the-kernel-qualifies-material)
validates closed, oriented shells and distinguishes disconnected regions
and cavities. FreeCAD saves versioned native topology and verifies it
against the field and carriers on reopen. Mapped references can break
when a feature disappears or an edit changes its role. General Part
operations on implicit faces and whole-solid STEP export remain open.

- The older uniform-grid extraction is a visualization approximation. The standalone/addon
  baseline duplicates triangle vertices; native extraction shares vertices.
  Computational-domain boundaries are not capped; explicit box fields can
  supply cap surfaces. Grid sampling can miss thin components,
  tangencies, and multiple roots along an edge. There is no general guarantee
  of watertightness, geometric error, or correct topology for arbitrary fields.
- Ray intersection detects sign-changing roots and sampled roots; unsampled
  tangencies and thin crossings may be missed. Native rays require exact zeros
  for unbracketed sampled hits; see the separate native query tolerance contract.
- Projection finds a local constrained stationary point, not a certified global
  nearest point. The native solver constrains accepted iterates to the domain
  and returns explicit convergence/failure diagnostics. The older standalone
  solver requires a separate domain check. Viewport probes do not replace
  FreeCAD semantic selection, and sampled quality reports do not certify solids.
- Bounded plane-patch and cylinder intersection curves are implemented in the
  standalone engine. General trimming topology, validated manufacturing solids,
  physical wall thickness and whole-solid STEP export remain roadmap work.
  Local fitted open B-spline faces now support tested Part clipping and STEP
  round-trips. The prototype's mixed Booleans operate in field space.
  The matched native path uses the field-aware builder described above.
  Ordinary OCCT Boolean algorithms still require conventional operands.

## License

Project code is licensed under **LGPL-2.1-or-later**, matching FreeCAD. The
[LICENSE](LICENSE) contains the same LGPL 2.1 text as `FreeCAD/LICENSE`.
Upstream and third-party components retain their own license notices,
including the OCCT submodule.

