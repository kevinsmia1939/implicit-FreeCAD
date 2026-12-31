# Stage 2 native geometry

The [mixed topology gate](stage-4-acceptance.md#stage-2-mixed-boolean-topology)
covers the boundary of the retained material. A result has OCCT faces sharing
actual edges and vertices. The original scalar field defines the implicit
surface. The conventional operand supplies the other surface equations.
A separate checked tessellation supplies display coordinates and normals.

For a **10 × 10 × 10 mm gyroid**, start `build-freecad-occt8/bin/FreeCAD`,
choose **Implicit Modelling** and click **Add gyroid**. The first entry in its
menu is **Add editable gyroid boundary (10 mm cube)**. Edit the new **Gyroid
boundary** in the Data tab. Open the [workbench guide](implicit-modelling-workbench.md)
for a cylinder example and the alternative solid workflow.

## What the boundary represents

| Operation | Operand order | Retained material |
| --- | --- | --- |
| Common | Either | Inside the solid and F ≤ 0 |
| Cut | Solid first | Inside the solid and F ≥ 0 |

An editable gyroid with **Operation** set to **Cut** already represents the
opposite sign. A subsequent operation uses that sign. The entire conventional
solid must fit in the field's computational box. The check uses the field's
local frame, including a shared assembly placement when present.

- FreeCAD accepts a primitive negative-inside gyroid or sphere and the editable
  gyroid recipe. The kernel also accepts an immutable C² field implementing
  `Geom_ImplicitDifferentialBounds`. Its Lipschitz, Hessian and evaluation
  error bounds must hold over the padded evaluation volume.
- A carrier is one closed, forward, conventional solid. A compound with exactly
  one child at each level can wrap it. The bridge preserves locations and
  orientations and rejects extra solids or loose geometry.
- Supported carriers include convex straight-edged polyhedra, spheres, axial
  spherical segments, circular cylinders and nondegenerate conical frusta.
  Revolution sectors must have a sweep strictly between zero and π.
  A planar carrier or full revolution carrier can have parallel cylindrical
  through-holes. Each hole must have complete circular rims on two opposite
  planar caps and positive clearance to its neighbors and the outer walls.
- An operation can return multiple retained patches on one source face,
  holes within wires, disconnected sheets, several material regions, internal
  cavity boundaries, the whole carrier or an empty result. A component labels
  one connected boundary. A region can include an outer component and cavities.
- A reverse Cut, a mixed Fuse, an unrestricted field graph, arbitrary spline
  or toroidal carriers, a blind or intersecting bore and a general Boolean of
  two previous boundaries are outside this algorithm. Unsupported inputs are
  rejected before a generic UV operation can consume a mathematical face.

The boundary owner contains a compound of faces. Enable **Build Solid**
for [Stage 3](stage-3-native-solids.md) to run the additional checks and
build `TopoDS_Solid` regions. Both modes use the field-aware interface.
Wall thickness, manufacturing validation and STEP interchange remain
separate concerns. The [restricted solid factory](native-solids.md)
remains a separate command.

## From equations to native topology

1. `BRepClass3d_ImplicitTrim::Build` checks the field and the solid, validates
   a private B-Rep copy, derives oriented support inequalities and checks cap
   geometry, finite extents and domain containment. The zero set, mask and
   outer placement move together. Numerically close placements never trigger
   the exact shared-frame path.
2. For [exact gyroid repeats](periodic-gyroids.md#how-construction-works)
   the builder can check a chart or a grid once and repeat it with shared
   seam vertices. Only exterior sections get caps. The general subdivision
   uses a padded, staggered lattice and conforming longest-edge
   bisection. A cell can be discarded only when interpolation bounds exclude a
   possible retained boundary. Equal signs at all corners alone cannot exclude
   a small enclosed component. Neighboring cells share roots by the minimal
   grid simplex and the set of active equations. No proximity welding is used.
3. The oriented reference complex is checked for opposite edge use and
   connected cyclic vertex links. Connected components of one support give
   face patches. Signed volumes and solid-angle winding distinguish an
   interior cavity from a separate piece of material. A sparse separating
   cover identifies multiple disconnected field sheets under one mask.
   The cover expands each reference triangle box by the allowed displacement.
   It keeps uncontested cells and splits only those claimed by several sheets.
   The point and bracket tests use the same disjoint leaves. A bracket must
   fit throughout its extent, including every layer it crosses. Unresolved
   overlap or a storage limit prevents publication.
4. An implicit patch is a `BRep_TImplicitRegion` with the original field,
   local domain, analytic restrictions and optional component selector.
   A conventional patch retains its analytic plane, sphere, cylinder or cone.
   Each curved support uses four parameter charts to keep wires away from
   parameter singularities. The additional chart cuts do not remove material.
5. The builder makes a shared native edge for each boundary chain between
   junctions. Closed chains have a closure vertex. Degree-one B-splines with
   matching parameters approximate the 3D curves and conventional p-curves.
   Both curves use the same normalized 3D chord lengths for their knots.
   This keeps short spans near a saddle from looking stationary in a wire
   check. The internal knots stay out of the topology. Every edge has
   opposite uses with the same OCCT identity. Each conventional wire and face
   passes `BRepCheck_Analyzer`. Mathematical faces use the field-aware checks.
6. `BRepTools_History` associates original faces, edges and vertices with
   modified, generated and removed results. A retained input corner can share
   its vertex with contact metadata. Local numeric subnames belong to a
   particular result. A recompute clears obsolete picks. Stable references
   across arbitrary topology changes remain a later integration task.

`Result::Query` evaluates the frozen equations. A definite inside or outside
answer carries a lower clearance bound. A boundary answer requires strict
witnesses on both sides within the requested distance and a bracket no wider
than 1/256 of that distance. At an acute intersection the solver proposes
an interior witness by solving up to three linearized constraints together.
It checks the actual inequalities and distances before accepting the point.
Inconclusive probes return `UNKNOWN`. Projections
and sign brackets respect component selectors, exclusions and bore interiors.
Sampled ray queries can miss unbracketed roots. They are independent of
the subdivision used to determine topology.

## Tangencies and singularities

- The default periodic box has eight exact zero corners. A checked monotone
  corner model separates six split cones from two isolated contacts. A
  bounded local jet holds each anchor fixed and the independence test applies
  to every proper active subset. The isolated zeroes never create tiny faces.
  The two material signs retain different corners.
- `BRep_ImplicitSphereOps::ClassifyContact` compares binary64 data using
  exact dyadic products. `TangentBoolean` preserves a point vertex and source
  labels separately from the regularized sphere result. The ordinary sphere
  `Boolean` interface continues to reject tangency.
- In the mixed builder, proven sphere contacts can return a separate native
  point or a tangent circle. The supported cases include two spheres,
  cardinal planes, cardinal cylindrical generators and coaxial cylinders,
  including bore walls. The cardinal cases require lossless coordinate sums
  and strict containment on all other limits at the contact. A FreeCAD
  feature at the origin may contain an explicit placement. Each datum must
  be exactly the identity in the working frame. A nearly zero translation
  or a product that rounds to the identity does not qualify. Common at a
  purely exterior contact has no volume faces. Subtracting a ball that makes
  a pinched internal cavity fails explicitly.
- At levels ±1.5 the gyroid attains isolated extrema. Pairwise application
  of 2|ab| ≤ a² + b² bounds the three terms by 1.5 in magnitude. Equality
  fixes the phases to odd multiples of π/4 with the matching signs.
  The builder enumerates those points under a work limit, handles empty
  or full regularized material and rejects extrema on the carrier.
- Unresolved tangency, rank loss, coincident surfaces, insufficient coordinate
  precision, an ambiguous selector or exhausted limits publish no partial
  boundary. For example, the default box at level 1 has a nontransverse
  contact. Changing the level by an arbitrary offset to force success would
  change the requested part.

## The 0.1 mm budget

The target is a model length. A gyroid value has no units. Whole-period
boxes can use [separate chart and transport bounds](periodic-gyroids.md#how-construction-works)
within the same total tolerance. For each potentially active inequality
the general adaptive solver bounds the error between the smooth function
and its nodal linear interpolant. With Hessian norm bound H, tetrahedron
diameter D and radius R about its centroid, the Taylor contribution is at most
H × min(R², 3D²/8) / 2. The bound also includes evaluation error and the
corner adjustment where applicable. For a gyroid of period P, the symmetric
Hessian has absolute row sums bounded by 2 × (2π/P)². Each row is bounded
by two dot products of pairs of unit sine/cosine vectors.

The solver bounds the smallest singular value of the active gradient system
from below, subtracting gradient variation and the linear gradient defect.
This controls the change from the mathematical equations to the affine
ones on the same local normal space, including adjoining cells. A nonpositive
lower bound requires refinement. The norm of the equation errors divided by
the lower bound limits travel in model units. Travel must stay within both
59% of the requested tolerance and half the cell diameter. The remaining
allowance covers curved charts, coordinates and the display upload.

When two field sheets claim the same cell of the separating cover, the
builder tests a smaller, local displacement bound. It indexes all potentially
active terminal tetrahedra, including those without a reference triangle.
For padding d, every tetrahedron intersecting the expanded cell must bound
motion over the unit deformation interval by less than d, with an arithmetic
reserve. A point followed backwards from the cell then cannot leave this
neighborhood before reaching its reference triangle. If this test fails,
the builder keeps the previous bound. This local refinement never reduces
the reported whole-model bound.

| Reported by `ImplicitOCCT.inspect_trim` | What is included |
| --- | --- |
| `transport_bound` | Maximum accepted displacement and any common placement allowance |
| `native_curve_bound` | Travel, 3D to p-curve deviation and arithmetic margin |
| `native_surface_bound` | Travel, larger of edge and surface deviations, any excess chart coverage and arithmetic margin |
| `upload_bound` | Maximum measured vertex displacement to the uploaded coordinates plus a rounding margin |
| `curve_bound`, `surface_bound` | Respective native budget plus the upload allowance |

A directed UV boundary and winding test check the coverage of conventional
faces. Nonpositive UV triangles require an additional distance check against
that boundary. Shared nodes supply both sides of each visible edge. Analytic
normals are distinct across creases and continuous on a single smooth support.
A translated dyadic grid makes the uploaded binary32 coordinates exact for
an integer triangle-contact audit. Each coordinate uses its local binary32
spacing, up to five extra bits near the origin. Integer coordinates stay
within ±2²⁹. If rounding collapses a short edge, the renderer can translate
the whole display frame to a nearby vertex and retry with the same contact
budget. It tries up to four origins with up to five rounding offsets each.
If these trials fail, a final pass groups nodes connected by edges shorter
than eight spacings of the coarsest grid. For each group it tries local
offsets and, if necessary, displacements of up to 32 spacings per coordinate
before rounding. This leaves the native vertices and curves unchanged.
Every candidate must pass distance, orientation and contact checks on the
complete buffers. The upload bound includes any local displacement.
These engineering bounds assume the supplied differential bounds and ordinary
floating-point evaluation. They concern model geometry and uploaded coordinates.
They do not certify GPU rasterization, manufacturing error or a minimum feature size.

FreeCAD defaults to depth 18 and limits work to 4,000,000 cells, 600,000
triangles and 2,000,000 component-cover cells. The depth limit can be set
between 1 and 18. The display audit allows up to 50,000,000 box tests.
Hidden chart edges can be shown with **Show Chart Edges**. Rotating the camera
does not rebuild the geometry.

The view keeps the audited surface buffers while changing colors or toggling
edge, vertex and contact display. Separate Coin switches control physical
and chart-only lines and points. The active pick map contains only visible
nodes. Replacing the geometry releases the old display. Hiding the object
also releases it unless a link needs the shared scene. The [GUI regression](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py)
checks node identity across appearance changes and repeats viewport ray
picks with each layer hidden and restored.

On this development machine, the median time for a single appearance change
on the two-period gyroid fell from 249–262 ms to under 1 ms. The probe timed
four assignments per property for the two colors and the edge, vertex and
contact switches, with GUI updates between assignments. These timings exclude
redraw and describe the property handlers only. No additional call to
`trim_display` occurred during any of these changes.

For scripted screenshots, wait for the background build to finish and call
`Gui.updateGui()` after activating the document. The viewer updates its
clipping planes on redraw. A call to `saveImage` before the first redraw can
still use the camera limits from the empty scene. The GUI test checks that
the first redraw after creation and restore includes every display point in
the camera's depth range before any scripted refit.

## Reference measurements

These are adaptive results from the matched 8.1 build on 2026-12-27.
See the [new repeat measurements](periodic-gyroids.md#measured-creation-times)
for the default and two-period boxes with the periodic builder enabled.
Lengths are in mm. Each row gives the number of material regions, native
faces/edges/vertices including chart seams, and disposable display triangles.
Bounds are rounded **up**. The last column includes the upload allowance.

| Model | Operation | Regions | F/E/V | Triangles | Native curve bound | Upload × 10⁻⁹ | Surface bound |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| Default | Common | 1 | 13/30/19 | 66,018 | 0.058995 | 378 | 0.058995 |
| Default | Cut | 1 | 13/30/19 | 65,964 | 0.058995 | 378 | 0.058995 |
| Edited | Common | 2 | 19/42/28 | 51,588 | 0.058998 | 352 | 0.058999 |
| Edited | Cut | 1 | 11/30/20 | 52,842 | 0.058998 | 352 | 0.058999 |
| Cylinder | Common | 1 | 8/18/12 | 33,470 | 0.065929 | 262 | 0.066530 |
| Cylinder | Cut | 1 | 8/18/12 | 33,616 | 0.066413 | 265 | 0.068847 |
| Drilled | Common | 1 | 18/48/31 | 74,454 | 0.070080 | 378 | 0.071498 |
| Drilled | Cut | 1 | 18/48/31 | 74,594 | 0.070397 | 378 | 0.073335 |
| Two periods | Common | 1 | 25/66/43 | 297,616 | 0.058997 | 387 | 0.058998 |
| Two periods | Cut | 1 | 25/66/43 | 297,054 | 0.058997 | 387 | 0.058998 |

The default is the 10 mm cube at the origin with period 10 mm and level zero.
The edited box is 9 × 10 × 10 with period 11 mm and level 0.21. The cylinder
has radius 3 mm and height 10 mm. The drilled cube has a through-bore of
radius 1.75 mm. Both axes run through (5, 5) parallel to Z. The two-period
case has a 5 mm period on all three axes of the default cube.

The cylinder rows use `Part.makeCylinder`. The editable `Part::Cylinder`
uses an extruded disk. Its equivalent geometry produced 33,480 and 33,636
display triangles with the same native counts and bounds at the precision
shown. Both constructions agreed with independent inside/outside tests
at 5,000 sites per operation.

Tightening the tolerance refines the display. In both of these Common
operations the face, edge, vertex and region counts stayed unchanged.

| Tolerance (mm) | Default triangles | Surface bound (mm) | Cylinder triangles | Surface bound (mm) |
| ---: | ---: | ---: | ---: | ---: |
| 0.100 | 66,018 | 0.058995 | 33,470 | 0.066530 |
| 0.075 | 69,104 | 0.044218 | 34,822 | 0.051789 |
| 0.050 | 99,062 | 0.029501 | 51,448 | 0.034173 |
| 0.025 | 155,800 | 0.014702 | 99,286 | 0.016926 |

The [independent reference check](../tests/freecad_occt8/trim_reference.py)
repeats these refinements, checks the direction of each gyroid and cylinder
normal against the analytic gradient and verifies that the chart cuts are
smooth. The two sides of each material crease use distinct normals.
The [GUI check](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py)
reads the actual Coin coordinates, translation, normal vectors, face
indices and visible edge and vertex indices back from the scene. It compares
them with the checked buffers for the default gyroid, a reopened placed
gyroid and a cylinder Common. The [Draft check](../FreeCAD/src/Mod/Implicit/Tests/draft_face_snap_gui_smoke.py)
projects actual viewport picks onto the gyroid and cylinder and verifies
midpoint and endpoint snaps on their shared boundary.

For distances to the mathematical surface, the reference check
solves the gyroid as a sine with a phase shift along each probe line. It
measures distances from the resulting surface points to uploaded field
triangles, and from intersections on the analytic carrier to uploaded
field-to-carrier edge segments. Across the ten rows, 13,470 surface checks
gave a maximum below 0.009680 mm and 7,156 curve checks gave a maximum below
0.006073 mm.

In the reverse direction, the test brackets a zero of the original equation
from each eligible uploaded triangle centroid or edge-segment midpoint. It
uses the local gradient on a field patch, a line on a plane or a unit-speed
helix on a cylindrical wall. The offset to the support plus the bracket
distance bounds the distance to a root. The test only uses points farther
than the reported bound from every other carrier wall. Separate kernel tests
cover the junctions. Of 761,027 field triangles and 30,749 mixed edge
segments, 706,243 centroids and 28,625 midpoints met this condition.
The largest distances to the brackets were below 0.007909 mm and 0.009171 mm
respectively. Both directions provide sampled checks of the geometric bounds.

The same test also checks a ball, a spherical segment, a cylinder sector,
a frustum, a conical sector and a plate with two through-bores. It uses
period 10 mm and level 0.173. Across these six carriers and both signs,
60,000 point classifications agreed with the independent equations.
For each carrier, the minimum of the signed distances to its limiting walls
is 1-Lipschitz and vanishes on the carrier boundary. The largest absolute
value of this function across 120,550 uploaded carrier nodes was below
0.008263 mm. This is a necessary check on displacement. At a junction it
can underestimate the distance to the true boundary. The largest reported
surface bound for these twelve results was below 0.073171 mm.

For a direct distance check, the test takes horizontal sections of the
spherical, conical and cylindrical walls, including both bores. It samples
the retained side of each analytic arc and bisects sign changes of the
gyroid along the arc. Across the two operations, 21,660 wall samples were
within 0.007234 mm of an uploaded curved triangle. At 578 crossings the
distance to a native field-to-wall edge and the distance to an uploaded
edge were both below 0.005826 mm. The native check reads the degree-one
spline poles from the OCCT edges. The display check uses the final Coin
coordinates. These samples check the located crossings and do not count
unbracketed roots.

Another test tilts a cylinder and two frusta relative to the field at four
orientations. It builds each carrier directly on the tilted axis and by
rotating a vertical solid. With both operations this gives 24 pairs and
239,988 point classifications against the equations. Every pair agreed
on the number of material regions, connected boundary components, Euler
characteristic, patches per support after merging chart cuts and intersection
chains per pair of supports. The raw face, edge or vertex counts differed
in nine pairs because the starting longitude of the curved support changed.
This is one reason to treat numeric subnames as local to one construction.

The second component of the edited Common is visible close to the origin.
On the three outer sides of the half-millimetre corner cube, one term of
the gyroid alone is at least sin(π/11) cos(π/11) > 0.21. All three terms
are nonnegative there. The origin is inside, and each axial intercept is
11 asin(0.21) / (2π) ≈ 0.370405 mm. The FreeCAD test checks those intercepts
and the separate four-face component.

![Edited gyroid with the small separate corner to the left of the larger region](images/stage2-placed.png)

The viewport above shows the edited model after saving, reopening and
rotating it. The small patch to the left belongs to that second material
region. The selection test checks actual viewport hits on the reopened part.

### Near a change in topology

The [close-sheet regression](../OCCT/src/ModelingAlgorithms/TKTopAlgo/GTests/BRepClass3d_ImplicitTrim_Test.cxx)
checks two independent root pairs in the default cube. At level 0.999 the
equation on y = z = 0 reduces to sin(kx) = 0.999, with k = 2π / 10 mm.
The roots are about 0.142364 mm apart. At level 1.4143 the line through
(6.25, 5, 7.5) in direction (0, 1, −1) gives √2 cos(t) + sin²(t) = 1.4143
in phase units. The two nearest roots are about **0.077343 mm apart**.
Both Common and Cut keep each pair on different patches. Each root has
exactly one matching selector and a boundary witness within 0.001 mm.
This tests separation below the requested error tolerance for this case.
It does not set a minimum supported feature size.

The [level sweep](../tests/freecad_occt8/trim_sweep.py) exercises Common
and Cut at 36 levels. At ±1 and the nearest binary64 inputs to ±√2, the
builder reports unresolved contacts or saddles in both operations. The
other 64 results include empty regions, whole cubes and isolated extrema.
Their maximum uploaded surface bound was below 0.059002 mm. Across those
results 7,966 classifications agreed with direct equation evaluation.
On all twelve cube edges, the test compares the native history with the
ordered solutions of sin(kt) = level. The 504 interior roots all had
distinct vertices within each result. The largest distance from a root
to its uploaded vertex was below 0.004341 mm. Near a double root the test
also checks that each vertex stays within half the distance to its neighbor.

Run the numerical checks directly from the repository root.

```bash
build-freecad-occt8/bin/FreeCADCmd "$PWD/tests/freecad_occt8/trim_reference.py"
build-freecad-occt8/bin/FreeCADCmd "$PWD/tests/freecad_occt8/trim_sweep.py"
```

## Try the API

Run in the matched FreeCAD console. The first example creates a live document
feature. The second keeps the result in a private owner and inspects its
original OCCT topology.

```python
import FreeCAD as App
import ImplicitOCCT as native
import ImplicitTrim
import Part

doc = App.newDocument("GyroidExample")
gyroid = ImplicitTrim.create_gyroid(doc)
cylinder = doc.addObject("Part::Cylinder", "Tool")
cylinder.Radius, cylinder.Height = 3, 10
cylinder.Placement = App.Placement(App.Vector(5, 5, 0), App.Rotation())
doc.recompute()
doc.commitTransaction()
boundary = ImplicitTrim.create(gyroid, cylinder, "Common")

field = native.gyroid(10., .21, (-10.,)*3, (10.,)*3)
tool = Part.makeCylinder(3., 10., App.Vector(0, 0, -5))
owner = native.native_trim(tool, field, "cut")
report = native.inspect_trim(owner)
assert report["surface_bound"] <= .1
edge = native.trim_edge(owner, 1)
vertex = native.trim_vertex(owner, 1)
field_history = native.trim_history(owner, "Field", 1)
print(report["face_count"], report["edge_count"], report["vertex_count"])
print(field_history, native.classify_trim(owner, (0., 0., 0.), .001))
```

`ImplicitTrim.create` builds synchronously when called directly. The GUI
commands stage work privately and allow cancellation. They check the exact
field and binary carrier records again before publication. Live edits discard
superseded jobs. [Stage 4](stage-4-freecad-integration.md#save-restore-and-repair)
adds a shared topology record to the original FCStd recipe and verifies
it on restore. Triangles and numeric selection indices are transient.
Use [mapped names](stage-4-freecad-integration.md#follow-an-element-through-edits)
for persistent references. FreeCAD can retain empty
declarations of the transient properties in `Document.xml`. It restores
ordinary Part shapes through their own document properties. A restored or
rebuilt Part shape may have a different binary record for the same geometry.
Use those records to check for changes during a build. They do not provide
persistent identifiers across document sessions.

Topology indices in the FreeCAD facade start at one. A source number of zero
denotes the field. `trim_face` returns an opaque mathematical face or an
independent conventional face. `trim_edge`, `trim_vertex`,
`trim_contact_edge` and `trim_contact_vertex` return independent Part copies.
`trim_history` distinguishes modified and generated topology, removal and the
two contact lists. Display node indices in `trim_display` start at zero.
`trim_contact_display` returns the optional marker coordinates, curve
indices, origin and a separate length bound. The first coordinates follow
the point contact list. The remaining coordinates sample the exact tangent
circles. The chord deflection plus binary32 displacement must fit within
the requested tolerance. These annotations do not enter the face complex.

## Rebuild and verify

Use the existing configured build directories from the repository root.
This run uses the matching OCCT 8 libraries, a separate OCCT test harness,
and two compile jobs with one FreeCAD link job. A fresh setup needs the
[OCCT fork build](occt-native-faces.md#isolated-build-and-tests) and
[FreeCAD configuration](../build-full-freecad.sh)
first. Do not mix 8.1 headers or libraries into the legacy 7.9 process.

```bash
set -e
cmake -S OCCT -B build-occt-implicit
cmake --build build-occt-implicit --target TKTopAlgo TKBO --parallel 2
cmake -S tests/occt_native_faces -B build-occt-implicit/native-face-tests \
  -DIMPLICIT_OCCT_NATIVE_BUILD="$PWD/build-occt-implicit"
cmake --build build-occt-implicit/native-face-tests --parallel 2
cmake -S FreeCAD -B build-freecad-occt8 \
  -DFREECAD_OCCT_BUILD_DIR="$PWD/build-occt-implicit" \
  -DFREECAD_PARALLEL_COMPILE_JOBS=2 -DFREECAD_PARALLEL_LINK_JOBS=1
cmake --build build-freecad-occt8 --parallel 2 --target \
  FreeCAD FreeCADCmd ImplicitGui _ImplicitOCCT ImplicitScripts ImplicitCylinderWorkTests \
  PartGui PartScripts Measure MeasureGui MeasureScripts Mesh MeshGui MeshScripts MeshTestData \
  StartGui PartDesignGui Draft DraftUtils TechDrawGui
cmake -S tests/freecad_occt8 -B build-freecad-occt8/migration-tests \
  -DIMPLICIT_MIGRATION_BUILD="$PWD/build-freecad-occt8" \
  -DIMPLICIT_OCCT_LIBRARY_DIR="$PWD/build-occt-implicit/lin64/gcc/lib" \
  -DIMPLICIT_OCCT_NATIVE_WORKER="$PWD/build-occt-implicit/native-face-tests/implicit_occt_native_worker" \
  -DIMPLICIT_MIGRATION_GUI_TESTS=ON -DIMPLICIT_MIGRATION_DRAFT_TESTS=ON
cmake --build build-freecad-occt8/migration-tests --parallel 2
```

Run the focused checks after a change. The runtime fixtures check the loaded
FreeCAD and OCCT paths. On a headless host the GUI checks require Xvfb.

```bash
build-occt-implicit/native-face-tests/implicit_occt_native_face_tests \
  --gtest_filter='BRepClass3dImplicitTrim.*:BRep_ImplicitSphereOps.*'
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests \
  --output-on-failure -R '^implicit_(occt8_((gui_)?native_trim(_reference|_sweep)?|gui_draft_face_snap|demo_(gyroid|trim|plate))|preview_contacts)$'
```

The [Stage 3 focused commands](stage-3-native-solids.md#rebuild-and-verify)
repeat the surface checks with solid validation enabled. Run the complete
suites before accepting a kernel or GUI change.

```bash
ctest --test-dir build-occt-implicit/native-face-tests --output-on-failure
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests --output-on-failure
```

In this checkout, the umbrella suite also runs the linked kernel tests,
the standalone tests and the compatibility checks. Its FreeCAD tests use
`build-freecad-implicit` with OCCT 7.9.3. The native OCCT 8 test executable
and worker run in separate processes. With these targets already built
and registered in the umbrella `build` directory, run the suite with

```bash
python3 tools/with_xvfb.py ctest --test-dir build --output-on-failure
```
