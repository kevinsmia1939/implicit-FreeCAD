# Native geometry and FreeCAD integration acceptance

The [Stage 4 checks](#stage-4-verification) cover the FreeCAD workflow
for [Stage 3 solids](#stage-3-verification) and [Stage 2 boundaries](#stage-2-verification).
See the [integration guide](stage-4-freecad-integration.md) for supported
inputs, examples and test commands. The original prototype phases have
separate numbering.

## Stage 2: mixed Boolean topology

- Shared box-edge roots and open-contour joining across adjacent faces.
- Multiple/nested boundary loops; retained-region splitting and cap construction.
- Curved conventional B-Rep operands, not only axis-aligned boxes.
- Field-aware intersection, splitting/classification/history and dispatch;
  explicit tangent/singular/ambiguous failure policies, no guessed topology.
- Numerical error budgets recorded against the 0.1 mm geometric target.

Evidence must include both operations and operand order, independent geometric
reference checks, shared edge/vertex identity, orientation, cap validity,
placement/scale cases, degeneracy/resource failures and source immutability.

### Stage 2 verification

The [geometry contract and reproduction commands](stage-2-native-geometry.md)
define the supported inputs, numerical assumptions and explicit failures.
The following runs used the fork's local builds and isolated Xvfb displays.

| Test suite | Result on 2026-12-27 |
| --- | --- |
| FreeCAD with OCCT 8.1 development | All 113 tests registered at Stage 2 passed. The full run passed 112/112 in 1,975.27 s. After adding the editable gyroid launcher test and expanding the tilted-carrier checks, the focused run passed 11/11 in 359.45 s. Ten names overlap. |
| Umbrella, including FreeCAD with OCCT 7.9.3 | 25/25 passed in 427.17 s. This run includes the legacy runtime guard, separate OCCT 8 worker and linked kernel suite. |
| Linked OCCT kernel suite within the umbrella run | 187/187 passed across eight suites in 397.10 s, including 23 mixed-trim and eight sphere cases. |

The [reference measurements](stage-2-native-geometry.md#reference-measurements)
cover five models with both operations. The largest reported surface bound
including the display upload was 0.073335 mm rounded up, within the 0.1 mm
target. The separate 36-level sweep checked 64 successful results and eight
expected refusals. No rejected case published a partial boundary.

The [kernel tests](../OCCT/src/ModelingAlgorithms/TKTopAlgo/GTests/BRepClass3d_ImplicitTrim_Test.cxx) use the
[public builder](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitTrim.hxx). Every successful mixed case that
calls `audit` checks the native topology and its display correspondence.

| Requirement | Evidence |
| --- | --- |
| Shared roots and joined open contours | `DefaultGyroidSharesAllBoxRootsAndRegularizesOnlyIsolatedCorners` checks all eight corners, one generated midpoint per source edge, one joined field face and both material signs. The audit uses OCCT identity for endpoints and opposite edge uses. The [level sweep](../tests/freecad_occt8/trim_sweep.py) checks ordered analytic roots against the native history and actual uploaded vertices. |
| Multiple regions and nested loops | `DisjointSelectorsAndMaterialComponentsOnRepeatedSheets` checks repeated sheets and separate material labels. `NestedWiresAndCavityLabels` checks annular caps, winding, internal cavities and an off-grid enclosed ball. The edited gyroid has an independently checked isolated component. |
| Closely spaced sheets | `CloselySpacedGyroidSheetsKeepDistinctAnalyticRoots` checks two root pairs for both signs, including a [0.077343 mm separation](stage-2-native-geometry.md#near-a-change-in-topology). `SparseComponentCoverChecksEveryLayerOfABracket` checks that gaps inside a bracket are detected. |
| Short spans near saddles | `VeryUnevenChordLengthsKeepTheSmallCapWiresValid` checks conventional wires with normalized chord-length knots at level 1.41421. The FreeCAD test at −1.4142 exercises local binary32 rounding and checks that all uploaded nodes remain distinct. |
| Curved and complex intersections | `FoldedCylinderCoversAllAnalyticAxialRootsBothSignsAndOrders` compares roots at 256 angles and checks interior points in both directions. Other cases include sphere segments, sectors, a rotated frustum, a wedge, two drilled holes, inner wall orientation and two exact bore intersection circles. Conventional caps pass `BRepCheck_Analyzer`. |
| Splitting, classification and history | The audit checks source labels, shared oriented chains and generated vertices. `EmptyAndUncutCarrierHaveExplicitHistory` checks removal and retention. `ClassificationUsesTheFrozenEquationsAndTwoSidedWitnesses` checks clearance and strict opposite signs near the boundary. Component masks also constrain projection and ray brackets. |
| Operations and dispatch | Common runs in either order. Cut takes the conventional solid first. Reversed Cut fails explicitly. The [FreeCADCmd checks](../FreeCAD/src/Mod/Implicit/Tests/native_trim_smoke.py) compare the worker and direct owners and their display data. The [GUI tests](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py) invoke real Part commands and exercise the workbench, live edits and native Coin picks. |
| Live Part features | The [drilled plate example](../examples/native_trim.py) uses a Part box, two cylinders and two linked Part cuts. The test probes the material between radii 0.85 and 1 mm before and after a bore edit, then changes the mixed operation to Cut. |
| Contacts and failures | The [sphere tests](../OCCT/src/ModelingData/TKBRep/GTests/BRep_ImplicitSphereOps_Test.cxx) and mixed tests distinguish exact tangency, near misses, point contacts, tangent circles, isolated gyroid extrema and unsupported singularities. `ExplicitIdentityLocationsPreserveExactContacts` distinguishes stored identity placements from tiny translations. Coincident or ambiguous supports, pinched cavities, blind holes, invalid inputs, exhausted budgets and cancellation publish no partial result. |
| Scale, placement and ownership | `ScaleChangesWorldLengthErrorAndRefinement` checks accuracy after scale changes. Placed fields, shared rotations, preserved source identities and moved selectors are covered. Before/after snapshots check immutability. Returned Part elements are independent copies. |
| 0.1 mm error control | [Reference checks](../tests/freecad_occt8/trim_reference.py) measure from the equations to the display and back for five models and both signs. Analytic sections of six additional carriers check curved wall positions and intersections with both native and displayed curves. The [results table](stage-2-native-geometry.md#reference-measurements) separates samples from bounds. |
| Adaptive smooth display | Refinement from 0.1 to 0.025 mm preserves the topology counts in the default and cylindrical examples. FreeCADCmd checks analytic normals, continuity across chart cuts and distinct normals at creases. [Display tests](../FreeCAD/src/Mod/Implicit/Tests/PreviewContacts.cpp) check exact contact predicates. The GUI reads the coordinates, indices and normals back from Coin. |
| Selectable topology | The GUI checks face, edge, vertex and contact selection, replay after restore and cancellation during edits. [Draft viewport snaps](../FreeCAD/src/Mod/Implicit/Tests/draft_face_snap_gui_smoke.py) use the gyroid and cylinder equations and their shared edge and vertex with generic shape conversion disabled. |

The result is a field-backed boundary with conventional analytic patches and
bounded approximations of the shared curves. These checks cover the supported
carrier and field families. They make no general solid, arbitrary-surface or
exchange claim.

## Stage 3: usable native solids

- Trim-conforming surface meshes match the native boundary seams.
- Closed-shell construction, orientation and field-aware solid classification.
- Implicit-aware topology and geometric validation before claiming valid solids.
- Supported positive and negative cases tested; mesh incidence alone is not
  evidence for a native CAD solid or global geometric error.

### Stage 3 verification

Use the [native solids guide](stage-3-native-solids.md) for reproduction,
scope and numerical assumptions. The matched build runs the geometry
checks with `build_solid=True` and also tests the original boundary-only
path. The supported carriers, regularization rules and field contracts are
the [same as Stage 2](stage-2-native-geometry.md#what-the-boundary-represents).

The [OCCT body tests](../OCCT/src/ModelingAlgorithms/TKTopAlgo/GTests/BRepClass3d_ImplicitBody_Test.cxx)
inspect the compound, solids, shells, faces and oriented edge uses returned
by the [public API](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBody.hxx).
The FreeCAD tests exercise these same builds through the document,
background worker and viewport.

| Test suite | Result on 2026-12-28 |
| --- | --- |
| FreeCAD 27.1 with the OCCT 8.1 development build | 121/121 passed in 2,291.47 s, including GUI and Draft checks on a private X display. All eight solid-mode entries ran, including the narrow-gap and two-period island checks in the sweep. |
| Extended volume and seam test | After adding the 24 sphere cases, the runtime fixture and integration test passed 2/2 in 63.33 s. Both names also occur in the full run. The reported intervals and seam measurements matched a direct FreeCADCmd run. |
| Umbrella, including the OCCT 7.9.3 compatibility build | 25/25 passed in 446.83 s. The OCCT 8 worker and kernel harness ran in separate processes. |
| OCCT kernel within the umbrella run | 207/207 passed in 416.29 s across nine suites, including 20 solid and 23 trim tests. |
| Separate OCCT test directory | The same 207 tests passed again in 412.62 s. |
| Instrumented OCCT trim and body code | 43/43 passed in 220.15 s. AddressSanitizer, leak detection and UndefinedBehaviorSanitizer reported no failures. Instrumentation covered the 11 mixed trim and body source files in TKTopAlgo. |

An additional check reopened six local FCStd examples in the command-line
and GUI builds. Each restored its expected solid and shell counts. In
the eight-island and [64-island](stage-3-native-solids.md#two-periods-along-each-axis)
models, picking every island centre on screen returned distinct faces,
each mapped to the correct solid. Exceeding the display triangle limit
on edit cleared the previous solid, picks and bounds. Recovery produced
one solid with 64 cavities.

| Requirement | Evidence |
| --- | --- |
| Trim-conforming surfaces | The [shell audit](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBodyShells.cxx) matches every inter-face segment with the placed spline poles of its native edge. Each edge occurs in opposite directions on the two incident faces. Native vertices, parameters and conventional p-curves are checked. The display is disposable. No triangulation is attached to the native faces. |
| Closure and orientation | The kernel checks vertex links, wire and patch connectivity, orientation against the equations, shell Euler characteristics and intersections. Independent signed crossings check nesting. Cases include a single closed field face, a solid inside a cavity, repeated layers and eight islands or eight cavities. [FreeCADCmd](../FreeCAD/src/Mod/Implicit/Tests/native_body_smoke.py) checks oriented surface incidence and signs of shell volumes through the resulting subobjects. |
| Field-aware classification | Kernel tests remove the preview before queries. They check separate solid ownership, translated and rotated caps, verified two-sided brackets and facing sheets [closer than the query tolerance](stage-3-native-solids.md#close-sheets). The FreeCAD tests recheck rounded witnesses in world coordinates after rotations and translations up to 100 million mm. A 10 billion mm translation exceeds the precision budget in that test. Ambiguous cases return `TopAbs_UNKNOWN`. The [level sweep](../tests/freecad_occt8/trim_sweep.py) checks both material signs at 36 levels, including 64 successful builds, eight expected refusals and 504 native edge roots. At three levels close to the saddle it checks 450 boundary and 1,818 outside responses across individual islands and the union. A separate two-period check queries each island at every gyroid extremum. |
| Geometry and tolerance | The [surface reference](../tests/freecad_occt8/trim_reference.py) checks roots and upload distances in both directions. The largest reported bound in the five-model, two-operation comparison was 0.073335 mm rounded up, including the upload. Additional checks include 60,000 carrier samples, 21,660 wall samples, 578 roots, 24 tilted-carrier comparisons and refinement to 0.025 mm. |
| Independent material checks | The kernel requires a bracket per face, a separated region assignment, interior clearance and positive volume bounds per solid. Analytical volumes include a sphere, a bored sphere, a hemisphere in an oblique wedge, scaled cylinder intersections and nested layers. The [independent integrations](../tests/freecad_occt8/body_reference.py) use 11 gyroid models, both operations, 3,900 interior stock points, 1,515 points in bores and 4,389 analytic roots. A further [24 sphere cases](stage-3-native-solids.md#a-circular-seam-and-an-exact-volume) check exact spherical cap volumes and 7,041 native and displayed seam spans. The [measurements](stage-3-native-solids.md#reference-measurements) include checks on individual components. |
| Controlled failure | Reversing the gradient during the shell check or shifting the field during the material check invalidates a closed surface. Other tests cover raw fields, empty shells, detached owners, crossings, ambiguous rays, nontransverse contacts, unsupported operands and work limits. Cancellation at each qualification phase is followed by a successful rebuild. An exact tangent circle remains separate from the shell edges. Empty and contact-only results have no solid and zero volume. Failed results expose no partial geometry. |
| FreeCAD publication | [GUI tests](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py) check actual Coin buffers, layer visibility, picks, stale jobs, undo, redo, failed edits, restore and recovery. The [three examples](../examples/native_trim.py) query the selected solid before and after parameter changes and switching to Cut. FCStd saves the recipe and requalifies it on reopen. |

Stage 3 qualifies a field-aware OCCT solid. Stage 4 adds the mapped
names and supported Part operations described below. Arbitrary fields,
conventional UV algorithms on field faces, unrestricted Part Booleans
and exchange formats remain outside these guarantees.

## Stage 4: seamless FreeCAD integration

- Dedicated representation-aware geometry property, not arbitrary fields in
  Part::Feature::Shape or just an opaque capsule/Python recipe.
- Versioned topology persistence, ownership, restoration and migration tests.
- Integrated semantic selection/snapping and meaningful subelement references.
- Editing tools, live dependencies, recompute, undo/redo and failure invalidation.
- Representation-aware cross-workbench dispatch with explicit consumer contracts.
- Container/App::Link/placement handling; unsupported consumers fail safely.
- End-to-end GUI tests across create/edit/select/save/reopen/undo/redo workflows.

Manufacturing exchange (Stage 5) and nTop-scale compute/features (Stage 6) are
outside this goal's completion boundary, but existing invariants and upstream
licensing must be preserved. Stage 4 cannot be declared complete while Stage 2
or 3 requirements remain missing or merely supported by narrow proxy tests.

### Stage 4 verification

The verification scope is the supported Stage 2 and 3 geometry together
with the [FreeCAD consumer contracts](stage-4-freecad-integration.md#selections-and-consumers).
The runs use the two fork builds on this workstation. GUI tests run on
private Xvfb displays with separate configurations.

| Requirement | Evidence |
| --- | --- |
| Owned representation | [TrimGeometry](../FreeCAD/src/Mod/Implicit/App/TrimGeometry.h) implements the persistent `Geometry` property and `Data::ComplexGeoData`. The [consumer checks](../FreeCAD/src/Mod/Implicit/Tests/native_trim_consumer_smoke.py) verify placed snapshots, detached copies, facet provenance, individual solid queries and refusal of implicit faces as Part shapes. |
| Storage and migration | [Nine OCCT cases](../OCCT/src/ModelingAlgorithms/TKTopAlgo/GTests/BRepClass3d_ImplicitTrimIO_Test.cxx) exercise both sides, disconnected components, curved supports, placements, empty and contact cases, changed inputs, cancellation and malformed records including a valid checksum over inconsistent topology. The [FCStd test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_persistence_smoke.py) checks file and inline storage, recipe migration, transactions, ownership after close, stale records, missing members, unsupported versions and deliberate repair. |
| Restore failure and recovery | The [damaged-file GUI test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_restore_gui_smoke.py) truncates one record while retaining a dependent graph and cached Part results. It checks immediate withdrawal of an annotation, a reference, an extrusion and a compound, then repairs, saves and reopens the chain. It removes the original source through a link and checks undo and redo. Healthy documents also keep these consumers unavailable during verification. |
| Semantic selections | [LinkSub and LinkSubList](../FreeCAD/src/Mod/Implicit/Tests/native_trim_reference_smoke.py) follow mapped elements after a radius edit and reordering of the source shell. The same test checks old numeric suffixes, eight separate islands, copying, changing sides, failure and recovery after reopening. [GUI selection](../FreeCAD/src/Mod/Implicit/Tests/native_trim_workbench_gui_smoke.py) follows an edge that changes index. |
| Viewport feedback | The [mouse test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_highlight_gui_smoke.py) checks 18 hover and click sequences using Qt events and framebuffer comparisons. It covers the implicit face, a cap, a physical edge, a vertex, an instance with visible and hidden source, a contact circle and an isolated point. It checks control of the shared coordinate range on whole-object selection, instance isolation and clearing after layer changes, including under a stationary mouse. Direct visibility changes and the Space command preserve highlights for retained picks. The test compares the rendered pixels before and after toggling the source or its link. |
| Shell and solid selection | The same test clicks all eight islands through a rotated link, checks their independent highlights, follows one solid through an edit and drops it on changing sides. A clipping plane exposes an inner wall. The test compares the solid's highlight with the union of the shell highlights. The [consumer test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_consumer_smoke.py) checks face, edge and vertex membership, all eight cavities, mapped instance paths and refusal on boundaries and contacts. |
| Snapping | [Finite intersections](../FreeCAD/src/Mod/Implicit/Tests/native_trim_intersection_smoke.py) check segment direction, holes, clipping, tangencies, precision, placed snapshots and two crossings on one of eight islands. [Draft](../FreeCAD/src/Mod/Implicit/Tests/draft_intersection_gui_smoke.py) checks both hover orders, a rotated instance, hidden source, visibility changes, an edited sphere and stale selections. The existing [native trim GUI test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py) covers surface, edge and vertex picks. |
| Live references and measurement | [Measure](../FreeCAD/src/Mod/Implicit/Tests/native_trim_measure_smoke.py) checks position, length, area and distance across rotated links, unsafe coordinate magnitudes and recovery. The [GUI command](../FreeCAD/src/Mod/Implicit/Tests/native_trim_measure_gui_smoke.py) creates actual annotations, withdraws invalid results and checks them again after reload. A [live reference](../FreeCAD/src/Mod/Implicit/Tests/native_trim_consumer_smoke.py) supplies a conventional face to a Part extrusion. |
| Editing and recompute | The [task panel test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_editor_gui_smoke.py) uses the real buttons, pixels and scene paths. It checks private Apply, cancellation, invalid parameters, one-step commit, undo, redo, a linked edge, FCStd reopen, a competing transaction and document closure during work. The [workbench test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_workbench_gui_smoke.py) also checks shared fields and expression locks. |
| Placement | [Container checks](../FreeCAD/src/Mod/Implicit/Tests/native_trim_placement_smoke.py) exercise nested Parts, moving the result independently, shared transforms, exact lattice coincidences, link chains, LinkTransform and positive uniform input scale. They reject unsupported scales and instance types. Measure and Part references check the same placed endpoints. |
| Part dispatch and safe rejection | [Conventional feature tests](../FreeCAD/src/Mod/Implicit/Tests/native_trim_part_dispatch_smoke.py) cover eight operations, mixed containers, links, stale output removal and recovery. GUI commands reject unsupported Compound and Section inputs before creating a feature. Two ordinary boxes in the same Part still give a 600 mm³ intersection. |
| Composition | [Material tests](../FreeCAD/src/Mod/Implicit/Tests/native_trim_material_smoke.py) check both orders, contained reverse Cut, three same-field operations, a drilled carrier, analytic volume intervals and unsuitable inputs. The [GUI chain](../FreeCAD/src/Mod/Implicit/Tests/native_trim_material_gui_smoke.py) uses actual Part commands in a placed Part and through a link. It checks cancellation, edits, resource exhaustion, invalidation of the chain, recovery and restoration. |
| End-to-end examples | The [references demo](../examples/native_references.py) changes a measured edge from 6.201 to 6.220 mm and updates a conventional extrusion. The [material demo](../examples/native_material.py) resizes a through-bore. Both verify undo and redo. Six earlier Stage 3 files were also opened, migrated to new files and reopened without changing the originals. All 204 face and solid keys matched. |

#### Repeated gyroids

The [repeat checks](periodic-gyroids.md#independent-geometry-checks)
extend this matrix with direct measurements on large solid arrays. The
[editor test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_editor_gui_smoke.py)
commits the exact preview, checks native selection paths, saves and reopens
1,000 periods, previews 8,000, then exceeds the triangle budget and cancels.
The previously accepted solid and its selection paths must survive.
The test also revisits an exact recipe via undo history and checks
that a changed volume tolerance and an expired owner both start new jobs.
The [viewport test](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py)
waits for the first complete frame before checking every displayed point
against the camera's depth range.

The [kernel tests](../OCCT/src/ModelingAlgorithms/TKTopAlgo/GTests/BRepClass3d_ImplicitBody_Test.cxx)
also discard the display and classify points throughout the 8,000-period
solids at both pitches and with both material signs. At a 1 mm pitch,
an independent 10³ case fits exactly 82,008 triangles. Reducing the
budget by one must reject it without publishing geometry.
The contact tests check each overlapping pair once with an
available pool and again with all workers reserved, including rejection
and cancellation cases. [Archive verification](../OCCT/src/ModelingAlgorithms/TKTopAlgo/GTests/BRepClass3d_ImplicitTrimIO_Test.cxx)
reconstructs the older adaptive topology before reusing its identifiers.

#### Recorded runs for milestone 116

On 2026-12-31 the OCCT 8.1 fork passed **224/224** kernel tests in ten
suites. The umbrella suite passed **24/24** standalone and OCCT 7.9.3
compatibility tests, excluding the separately counted 8.1 kernel executable.

The full matched FreeCAD build passed **141/141 distinct tests** in
four batches. The runtime checks repeated as fixtures in those batches
count once. The BIM-free build separately passed **30/30** selected
checks. Both builds returned identical results for the seven large-array
reference models. The largest measured surface distance rounded up to
0.085317 mm. The [measurements and analytical bounds](periodic-gyroids.md#independent-geometry-checks)
cover all seven models.

The [manual stress test](../tests/freecad_occt8/repeat_stress.py)
verified 11,880 point classifications across 36 solid builds, eight
triangle-limit refusals and 16 cancellations. Neither Common nor Cut
exposed a partial result. Both rebuilt successfully after cancellation.
Six documents from the previous build retained all 590 mapped elements.
The [first gyroid](first-gyroid.md) and four new saved arrays reopened
in the BIM-free GUI with all displayed points in the camera depth range,
viewport hits and selection paths for faces, edges, vertices, shells
and solids.

#### Recorded runs for milestone 115

On 2026-12-29 the umbrella suite passed **25/25** in 479.97 s, including
the OCCT 7.9.3 compatibility process. One entry ran the **215/215**
kernel cases against the separate 8.1 fork in 448.945 s. These ten suites
include 20 body, 23 trim and eight topology archive cases.

The matched FreeCAD suite passed **140/140** distinct tests. The first
batch ran tests 1–105 in 1,267.63 s. The second ran tests 106–140 in
1,345.30 s, including two repeated runtime checks. Only the 140 unique
names count toward the total. These include all 121 Stage 3 entries, 17
additional Stage 4 workflows and two optional tests for [ordinary FreeCAD
models](../tests/freecad_occt8/standard_consumers.py).

The two optional tests run 11 upstream suites with the native module present.
All **527 command-line and 81 GUI tests** passed. They cover Part, Mesh,
documents, restore, recompute, group visibility and links. The isolated
profile hides the navigation cube during `TestViewProviderLink` so its
non-white pixel bounds measure only the linked part. The original image
assertions run unchanged. The [registration file](../tests/freecad_occt8/CMakeLists.txt)
specifies the runtime fixtures, success markers and timeouts.

Separate runs exercised eight command-line and six GUI workflows with
fine-grained recompute enabled. Removal, undo and redo also cleared and
restored the dependent outputs after deleting the gyroid or its link
in the measured file and the bore, intermediate Common or source gyroid
in the drilled file. Saving before initial verification preserved the
pending topology record. Saving during an edit's background recompute
stored the changed recipe with empty geometry. Reopening rebuilt the
live measurement, cap extension and chained Cut from those edited inputs.
Two open documents with identically named gyroids were also exercised
with overlapping edits, undo, redo, closing and reopening.

An isolated AddressSanitizer and UndefinedBehaviorSanitizer build ran the
**51/51** body, trim and archive cases with leak detection. In addition,
11 instrumented FreeCAD worker and module translation units ran **8/8**
command-line workflows against the instrumented OCCT code. The latter run
disabled leak detection for the embedded interpreter. These checks cover
the selected native code. They do not instrument every FreeCAD library
or the GUI.

Additional upstream regressions passed all 39 C++ Measure tests in six
suites, four tree selection tests, nine rubber-band selection tests and
seven Coin snapshot tests. The snapshot tests compared 40 rendered images,
including 11 Part display cases.

One separate [upstream color test](../FreeCAD/src/Mod/Test/TestSelectionVisual.py)
failed in both safe mode and a fresh ordinary profile. On a conventional
Part plane the difference between selected and hovered colors was 0.02745
under Xvfb. The test requires more than 0.15. All three tests in that
file passed with an isolated profile using orange hover (`#ff9f22`) and
blue selection (`#005bff`). The defaults, upstream tests and user preferences
were left unchanged. The native viewport checks used the default colors.

The solid and boundary suites reran the geometry checks on this build.
Across the ten main reference cases the maximum reported surface bound
was **0.073335 mm**, rounded up. Each level sweep returned 64 checked
results and eight expected refusals. The volume tests compared separate
reference integrals with the reported enclosures for 22 models.

The material tests compared **12,240** classifications against independent
equations. The maximum reported geometric bound in those cases was
**0.070047 mm**, rounded up. This is separate from the [two-direction
geometry measurements](stage-2-native-geometry.md#reference-measurements)
and from interval width in mm³. In a separate launch check each of eight
example documents opened in a fresh FreeCAD process. All 12 saved native
properties reached `restored` with fresh validation, including the
64-island model. Both [Python console examples](stage-4-freecad-integration.md#python-console)
also ran on the reopened documents. Changing the field updated the live
edge reference while its detached copy retained the old length.

In a separate GUI check, the context menu expanded a picked face, edge
and vertex to the enclosing shell and then solid. Using the saved views
of the 8- and 64-island examples, mouse clicks selected **72 distinct
solids**. Each passed its own centre classification and had a positive
volume interval. All **144 shell and solid references** survived another
save and reopen. A clipping plane exposed each of the eight cavities in
the Common example. At every cut, the solid highlighted exactly the union
of the visible shell pixels.

## Earlier milestone reports

These entries describe the state at each increment. The verification
tables above define the supported boundary, solid and FreeCAD workflows.

[Cylinder background jobs](native-cylinder-jobs.md) now privately requalify and
preview serialized graphs on the same bounded worker as box jobs. Document
adoption is explicit. GUI polling/publication guards and live editing remain
next; Stage 4 remains open.

[Cylinder execution control](native-cylinder-work.md) now propagates shared
cooperative cancellation through restored qualification, preview distance proofs
and exact contacts. Atomic sampling publication and recovery are tested. GUI
worker scheduling/publication is still next; this does not complete Stage 4.

[Restored cylinder material queries](native-cylinder-material.md) now accept
freshly verified stored geometry/solids with spatial bounds and explicit UNKNOWN.
Raw restoration still refuses until requalified. Background cylinder work,
live edits and general mixed Boolean/consumer gates remain; Stage 4 is open.

The restricted cylinder preview now qualifies exact triangle contacts and
certifies global surface distance (bound <= 0.1 mm) in the GUI. Background
requalification, live parameter editing and Stage 4 kernel gates remain open.

The restricted cylinder preview now has bidirectional wall-distance bounds in
addition to field-sheet and cap coverage. Triangle contacts and publication
policy remain before the overall display certificate; Stage 4 remains open.

Reverse cylinder sheet-to-upload coverage now uses a whole reference-chart
residual bound and a requested OCCT axial derivative lower bound. Side distance
and contacts remain before a total display certificate; Stage 4 remains open.

The uploaded cylinder cap fan now has a bidirectional mathematical disk-distance
bound. Whole-boundary certification still needs reverse sheet coverage, side
bounds and contacts, alongside the remaining live GUI and general kernel gates.

Whole uploaded field-triangle directed distance is now bounded in the restricted
cylinder preview. Reverse coverage, cap/side bounds and contact checks remain
required for a total display certificate; Stage 4 remains incomplete.

Milestone 102 adds an opt-in shared-boundary cylinder surface preview, analytic
normals and real native face/edge/vertex picking with typed owned subobjects.
Source geometry remains authoritative. Global surface-distance/contact coverage,
background work, live edits and broader placement/link/history consumers remain
open. Closed render incidence is not evidence for completing Stage 3 or 4.

Milestone 101 adds a dedicated cylinder geometry property/GeoFeature with actual
FCStd graph payloads, unverified restoration and explicit requalification.
CLI and GUI tree/whole-object lifecycle tests cover save/reopen and undo/redo.
Trim-conforming surface display, background publication, semantic viewport
selection and live source edits remain open, along with the broader gates below.

Milestone 100 requalifies the unchanged restored cylinder solid with fresh
geometry and bounded mathematical material volume. Export preserves topology
with fresh numeric provenance; loading clears certificates. This closes the
restricted API restoration path, not dedicated document/FCStd, conforming display
or live GUI lifecycle gates. Restored material queries and all broader Stage 2–4
requirements remain open; generic OCCT consumers are not enabled.

Milestone 99 adds bounded explicit persistence of the actual shared cylinder
solid graph. Restored topology is checked; geometry, volume and solid
qualification remain false. Stored-graph revalidation, document property/FCStd
integration and trim-conforming GUI display remain open, along with every
broader Stage 2–4 gate below.

Milestone 98 constructs an actual TopoDS_Solid for qualified full-disk cylinder
material, with topology/boundary geometry and bounded positive mathematical
volume gates. Validity is the explicit implicit-aware contract; generic OCCT
consumers are not enabled. Trim-conforming display, general partial/multi-sheet
support, dispatch/history, persistence and live GUI workflows remain required.

Cylinder material point queries now return mathematical membership with bounded
spatial tolerance and separate approximation-clearance reporting. They reuse
owned qualified geometry and preserve UNKNOWN results. This is not native solid
construction or generic OCCT classifier integration, and does not close Stage 3/4.

Milestone 97 qualifies both directions of native/mathematical boundary distance
for full-disk cylinder shells through whole-chart coverage and bounded witnesses.
This remains a sufficient restricted path. It does not construct a solid or
discharge material/volume, partial/multi-sheet, persistence or live GUI gates.

Cylinder trim tolerance coherence is now audited independently of topology:
combined contour/chord bounds and face/edge/vertex declarations must fit the
request. Generated field faces use that trim policy while retaining the primitive
source record. Neither the audit nor shell closure completes global geometry,
material-volume, solid, persistence or GUI acceptance gates.

Milestone 96 constructs an actual closed cylinder material shell for qualified
full-disk sheets. Native edge pairing, periodic self seams, vertex-link cycles,
face connectivity and Euler characteristic are checked. It does not validate
solid geometry/volume, construct a solid, persist the combined graph or complete
partial/multi-sheet and live GUI acceptance requirements.

Milestone 95 attaches an actual cylinder-restricted implicit face after full-disk
graph correspondence is qualified by axial derivative and end-disk sign covers.
Effective shared trim incidence and material orientation are checked. Proxy
reference validation is separate from mathematical correspondence. Partial and
multi-sheet attachment, shells/solids, persistence and GUI workflows remain open.

The axial-sheet prerequisite now bounds the axial derivative over a covering of
the finite cylinder. A strict common sign proves at most one root per fibre;
it does not establish projected region correspondence, components or wire
assignment. Folded/multi-sheet cases and actual face/shell/solid attachment
remain explicit gates. This sufficient subcase does not replace general support.

Cylinder field-boundary incidence now checks every actual side/cap edge use and
constructs opposite closed wires by shared native vertex identity. This does not
qualify interior surface components or wire assignments; implicit-face attachment
and shell/solid gates remain open, including when the boundary wire list is empty.

Milestone 94 constructs retained conventional cylinder-side material faces with
bounded field-contour edges and shared cap/seam topology. Both signs and open/
winding/full/empty cases are tested; FreeCAD exposes owned query snapshots and
detached face previews. This does not attach actual implicit faces, close or
validate solids, persist the combined graph or supply live GUI/source workflows.

After milestone 93, a periodic chart snapshot now owns logical seam nodes,
continuous UV coordinates, wrap-split circles and paired-p-curve seam edges.
Actual planar cap regions reuse those same circle edges and root vertices.
Cylinder-side material cycles, field-edge attachment and shell/solid validation
remain open. These shared native boundaries do not discharge those gates or the
remaining FreeCAD source/property/persistence/GUI acceptance requirements.

Milestone 93 constructs actual planar cylinder cap regions with shared vertices,
matching p-curves, material orientation, holes and ordinary OCCT face validation.
This qualifies the restricted caps, not cylinder-side or implicit-face assembly,
closed solids, native graph persistence or the broader Stage 4 workflows.

Milestone 92 traces constrained cap disks, retaining interior closed loops and
shared circle-root endpoint identities. This does not construct native cap
regions, cylindrical trims or solids; those and the Stage 4 consumer gates remain.

Milestone 91 adds explicit cylindrical field-domain storage, guarded queries and
schema-3 single-face persistence. Native cap regions, attached cylinder trim
topology, solids and their FreeCAD source/property workflows remain required.

Milestone 90 constructs analytic circular boundary edges sharing cylinder cap
root vertices, with orientation and sign-interval checks. Planar cap-region
closure, attached p-curves, cylindrical trim faces and Boolean solids remain
open; ring-edge qualification does not complete those gates.

Milestone 89 retains canonical cylinder end-cap root vertices and exact curve
endpoint IDs, with a separate incidence check and no anchors after failure.
Native cap regions, cylindrical trim topology and curved Boolean solids remain
open. Root IDs are snapshot-local and do not discharge surviving-reference gates.

Milestone 88 joins periodic cylindrical section graphs with shared seam root
identity and height-only open ends. Native end-cap sharing, curved trim topology,
retained regions and cylinder Boolean solids remain unimplemented gates.

Milestone 87 adds native derivative-bounded open-cylinder section queries as a
curved-operand foundation. It does not complete periodic seams, native cylindrical
trimming, retained regions or curved-operand Boolean solid acceptance.

Milestone 86 makes native-solid creation the primary Implicit Modelling toolbar
workflow. Private recipe staging precedes atomic field/box/boundary/solid
publication; expression-driven dimensions feed background recompute. This remains
restricted gyroid/box support and does not complete the gates below.

Milestone 85 adds restricted standard Part Common/Cut dispatch with private
worker staging and atomic source/solid publication. This does not discharge
general Boolean dispatch, curved operands or native-solid composition gates.

## Earlier integration evidence

[Local mathematical-face Near snapping](native-face-snapping.md) now checks an
OCCT projection with stationarity, distance and admissible sign brackets. Planar
caps honor actual trims/holes. Actual Draft triangle hits return distinct points
on the mathematical field without Part conversion. General constrained face
nearestness, intersection snapping/history and broader consumers remain open.

[Draft snapping](draft-native-snapping.md) now consumes stored native vertex and
finite-edge candidates through the core, without Part conversion or display-mesh
vertices. Real viewport snapping and Draft Line creation/save/reopen are tested.
Working-plane alignment safely skips non-Part geometry. Native-face/intersection
snapping, edit-surviving references and broader consumers remain required.

[Input instances](native-input-instances.md) now qualify same-document whole
links, nested aliases and translated box containers in the native pipeline.
Recipe link-scope migration, effective-matrix fingerprints, container movement,
shared-target task edits and unchanged restore are covered. Native corner
coordinates now round-trip through boundary records without 15-digit rounding.
This does not complete general placement, curved operand or consumer gates.

[Build feedback](native-build-feedback.md) now presents live source/solid state
through tree badges and a transient read-only View property. It preserves object
selection during refresh and avoids status writes inside unrelated transactions.
Boundary seam, solid validation and display qualification remain separate.

The [background native-solid backend](native-solid-jobs.md) adds private worker
snapshots, bounded scheduling, cooperative OCCT cancellation and guarded atomic
owner publication. The creation task now polls/cancels jobs, rejects stale inputs
and reuses initial display buffers. Editor Apply/OK now batch affected native-solid
builds with whole-group success and owned-transaction guards. Ordinary property
recompute now has an opt-in [background path](native-solid-recompute.md) with
transaction/lifecycle tests. Newly GUI-created boundaries and solids enable
background recompute; existing documents and synchronous factories retain their
policies. Broader integration gates remain open.
The [boundary preparation worker](native-boundary-jobs.md) now exposes private
tracing with cooperative cancellation. GUI source recompute now has an opt-in
guarded source-to-solid pipeline. Task panels now stage source preparation before
solid batches with transaction/rollback guards. GUI boundary creation stages its
initial work too. Everyday native-solid primitive exposure remains open.
This does not broaden the supported conventional operand family.
Display-only native jobs now share the worker and run the same checked-buffer
calculation with cancellable coverage/contact phases. Checked views now coalesce
jobs, guard generations/settings/live inputs and cancel on hide/deletion/document
closure. Actual GUI tests qualify heartbeat and solid-batch priority. Unchecked
cache misses now use the same scheduler; result conversion and upload use the GUI thread.

The [native-solid task editor](native-solid-editor.md) adds staged operation/build
controls, independent geometry depth, transaction rollback/failure recovery and
legacy migration. Exact translated corner boxes now preserve the same native
topology as directly built boxes; this is not general placed/curved-operand BOP.
General field graphs/source-link editing and all remaining gates stay active.

The [opt-in checked native-solid display](native-checked-display.md) now binds
proximity and exact contact checks to actual binary32 upload buffers, with
snapshot/settings-aware caching, failure invalidation and fresh restore checks.
It does not certify world transforms/pixels, alter native-solid proof flags or
change the default command. The primitive source editor additionally stages
period/level and Part::Box dimensions, preserving canonical workbench expressions
and exact unchanged inputs. It invalidates/rebuilds shared same-document native
peers inside the owned transaction and rejects unsupported custom-expression or
cross-document mutations. This does not qualify arbitrary parameter families,
source replacement or field graphs. The creation command now stages tolerance,
depth and work limits before building, with atomic failure/retry and optional
source hiding in the same undo transaction. Broader source/task editing, scheduling and every
unfinished Stage 2–4 acceptance requirement remain active.

Latest default-gyroid increment constructs actual corner-aware native trim
graphs for both operations, including shared canonical corner vertices and
separate excluded closed-set contacts. The field/domain are unchanged and
the seam target remains 0.1 mm. The later solid extension now qualifies the
restricted default operations numerically; corner-aware mesh/view/live GUI qualification remains before
switching the default GUI primitive. Unsupported legacy consumers reject explicitly.
See [corner boundary contracts](native-corner-boundary.md). The full goal
and curved-operand/snapping/history/consumer requirements remain active.
Schema-2 [corner persistence](native-corner-persistence.md) now retains policy,
contacts and actual native topology in FCStd/content transfer/undo/redo without
rebuilding. This advances document ownership only; it does not remove the
explicit mesh/viewport gates above or replace fresh solid qualification.
The [corner-aware physical classifier](native-corner-classification.md) now
supports regularized material, exact retained-corner witnesses and excluded-
contact distance bounds, including placed/restored native owners. This is
mathematical-region evidence, not stored native-solid/topology qualification.
The [whole-box corner homotopy/reference](native-corner-topology.md) now resolves
the default zero set's 2-D component plus separate isolated contacts. Actual
native attachment and solid qualification still remain; neither reference
incidence nor equal component counts closes that gap.
The [closed corner material reference](native-corner-region.md) now adds shared
caps, strict-volume connectivity and correct isolated-contact separation. Default
Common/Cut references each have Euler -2 and one material region. Actual stored
native correspondence/attachment and geometric/solid qualification still remain.
The [corner-aware graph/cap checker](native-corner-attachment.md) now matches the
stored graph to fresh traces and attaches native cap regions to the reference
with strict common retained witnesses and clearance. Whole implicit-component
attachment remains a separate required gate; this is not
native shell/solid or Stage 4 completion.
The [corner-aware trim-cycle checker](native-corner-trim.md) now matches complete
directed cycles with canonical shared corner anchors. Actual native 2-D face
restriction/membership, isolated-contact exclusion and whole-face validation
remain necessary before native-solid/default-GUI qualification.
The [native face-domain restriction](native-face-domain.md) now excludes both
isolated surface contacts using checked uniform-cone neighborhoods, including
owned/placed queries and saved topology migration. Whole restricted-face
attachment and geometric/native-solid qualification are still separate gates;
this is not a default GUI switch or Stage 4 completion.
The [corner-aware native shell extension](native-corner-shells.md) now attaches
whole restricted field faces and constructs actual native shells for both default
operations. It preserves exclusions, oriented edge pairing, cyclic vertex links,
face connectivity and reference Euler/material grouping. This is implicit-aware
topology qualification only: native geometric/solid validation, default GUI,
curved operands and all unfinished Stage 2–4 requirements remain open.
The [corner-aware cap geometry extension](native-corner-cap-geometry.md) now
checks both directed cap-region distance bounds with actual p-curve/edge/vertex
deviations and regularized side membership. It does not itself construct or
validate corner-aware native solids; factory/persistence/view integration and
every other unfinished Stage 2–4 requirement remain required.
The [corner-aware native solid extension](native-corner-solids.md) now qualifies
both default operations at 0.1 mm and persists actual restricted solids through
the native property/FCStd path. Restoration drops proof flags; explicit rebuilding
rechecks separately. Corner-aware mesh/view/live-task GUI qualification and
default-command exposure remain open, as do curved operands and every other
unfinished Stage 2–4 gate. Restricted default solids do not complete the goal.
The [corner-aware mesh/live-view extension](native-corner-mesh.md) now renders
both default operations opt-in, with canonical trim corners, actual subelement
picking, undo/redo and FCStd re-rendering. Display coverage remains uncertified
and the default command unchanged. Clipped coverage, broader live/task/parameter
workflows, curved operands and other unfinished Stage 2–4 gates still remain.
The [corner-aware clipped proximity extension](native-corner-coverage.md) now
supports both default operations through a separate numerical API, with fresh
uniform-cone exclusions and retained-side corner witnesses. This does not yet
qualify all GUI buffers/parameter edits or change the default command. Full
Stage 2–4 acceptance remains unchanged.

At goal start: root `6397787`, OCCT `459f71a3a9`, FreeCAD `dfb000b373`.
Restricted closed-loop gyroid/box Common/BoxMinusField native boundaries exist;
27 kernel cases, 22 OCCT-8 migration tests and 25 compatibility tests passed.
These establish only the restricted baseline. General edge crossings, conforming
gyroid meshing, validated mixed solids and most Stage 4 gates remain open.

First goal increment: native axis-aligned box crossings now use shared,
uniqueness-checked edge roots. Open contours join into closed implicit wires;
planar boundary graphs construct multiple regions and holes. New tests compare
crossing endpoints against independent harmonic solutions and exercise two-hole
versus two-disk caps. FreeCAD exposes crossing counts and a zero-gyroid demo.
This is Stage 2 progress, not completion of the overall goal. Curved operands,
conforming meshing, native-solid validation and Stage 4 integration are still open.
Verified checkpoint heads: OCCT `ef20e3f9d7`, FreeCAD `1daddc4c3a`; 30 kernel
cases, 22 migration CTest entries and 25 compatibility CTest entries pass.

Next increment: native mathematical-region classification now uses physical
distance lower bounds and cap/root witnesses, not raw field residuals or preview
meshes. The FreeCAD mixed recipe exposes immutable-snapshot classification with
explicit unresolved cases and failure invalidation. Whole-native-solid validity,
conforming surface meshing, curved operands and the Stage 4 property/persistence/
selection/editing/consumer requirements remain unfulfilled; the goal stays active.
Checkpoint heads: OCCT `1ba27f551a`, FreeCAD `256ccafef0`; 33 kernel cases,
22 migration entries and 25 compatibility entries pass. This evidence does not
prove completion of any remaining Stage 2/3/4 gate.

Next increment: explicit native schema-1 topology I/O now preserves the field,
shared cap/seam edges/vertices, planar p-curves and trim wires without numerical
recipe rebuilding. Loaded seam-bound metadata is explicitly unverified and
solid validity stays false. This advances topology persistence/ownership only;
dedicated FreeCAD geometry-property/FCStd migration integration, semantic
selection/editing/consumers and all other unfinished Stage 2/3 gates remain.
Verified heads: OCCT `aa6ced5047`, FreeCAD `eacfd7c7e6`; 35 kernel cases,
22 migration entries and 25 compatibility entries pass. This is not evidence
that the overall through-Stage-4 goal has been completed.

Next increment: a C++ ComplexGeoData property and typed native GeoFeaturePython
owner now persist mixed-boundary topology in FCStd, with immutable transactions,
restore without numerical rebuilding, input-consistency checks and explicit
corruption handling. Schema-1 recipes migrate in place with legacy limitations.
This implements a supported mixed-representation property path, not migration of
every field/sphere feature or completed semantic selection/consumer/placement
integration. All unfinished Stage 2/3/4 requirements above remain in scope.
FreeCAD checkpoint `d2fec1801c`; OCCT remains `aa6ced5047`. Property/object
content transfer, inline XML restore and static cross-document copy are tested;
interactive clipboard and broader container/placement consumers remain open.
Full suites pass 23/23 migration and 25/25 compatibility entries, including the
unchanged 35 kernel cases. These do not establish Stage 2/3/4 completion.

Next increment: native owned subelements and standard ComplexGeoData snapshot
access expose boundary lines independent of document lifetime. Seam identity
uses stored trim-wire edge order, not tracing/triangle order. The mixed GUI now
maps actual Coin ray hits to CapN/SeamN and provides whole-node detail paths.
Selection clears on snapshot replacement/failure. These are snapshot-local
indices, not persistent LinkSub history mappings. Snapping, stable naming,
implicit-surface picking, broader consumer/placement qualification and every
unfinished Stage 2/3 gate remain required; the full goal is still active.
Checkpoint: FreeCAD `1a514006be`, OCCT unchanged `aa6ced5047`; 23/23 migration
and 25/25 compatibility entries pass, including unchanged 35 kernel cases.

Next increment: a standard FreeCAD element map derives mapped native names from
the stored mesh-free topology digest. Typed-owner lookups and mixed GUI detail
paths reject stale mapped references instead of retargeting their old indices.
Real LinkSub tests cover unchanged save/copy, changed/cleared geometry, saved
unresolved links, undo/redo and exact recovery. This is conservative snapshot
invalidation, NOT tracking of surviving elements across Boolean/parameter edits.
Plain indices and legacy owners retain their documented limits. Semantic
history/snapping, broader consumers/placements and every unfinished Stage 2/3
gate remain required; the overall goal remains active.
Checkpoint: FreeCAD `e036a6855a`, OCCT unchanged `aa6ced5047`; 24/24 migration
and 25/25 compatibility entries pass, including unchanged 35 kernel cases.

Next increment: typed-owner getSubObject and GUI SelectionEx.SubObjects now
return owned native selected-element ComplexGeoData. Boundary lines/bounds and
pre-placed rigid queries are tested for every fixture subelement, transform=False
and nested App::Part paths. Unsupported sampling, mutation, persistence,
Part/native-property assignment and nonrigid transforms reject. This does not
qualify general consumers/App::Link/containers, integrated snapping/history or
the unfinished Stage 2/3 surface/solid/Boolean gates. The full goal stays active.
Checkpoint: FreeCAD `1f46ce6988`, OCCT unchanged `aa6ced5047`; 25/25 migration
and 25/25 compatibility entries pass, including unchanged 35 kernel cases.

Next increment: empty native subobject references now extract owned whole
ComplexGeoData. Rigid App::Link whole/subelement paths, both placement modes,
mapped cap links, Part-to-link paths, save/reopen and GUI native cap ray picking
have explicit regression coverage. External queries/instance-file restore are
tested with the source already loaded; source maps remain unchanged. Arrays,
automatic external dependency loading, missing files and all broader consumer/
instance modes remain unqualified. No completion claim follows for Stage 2/3
or remaining Stage 4 history/snapping/editing/workbench gates.
Checkpoint: FreeCAD `6f93521083`, OCCT unchanged `aa6ced5047`; 26/26 migration
and 25/25 compatibility entries pass, including unchanged 35 kernel cases.

Next increment: classifyNative now queries the mathematical region through whole
local/pre-placed ComplexGeoData. Separation/witness bounds account for rigid
placement precision and near-rigid stretch; exhausted precision remains unresolved.
Tests cover both operations, independent cap distances, cap/root witnesses,
stationary cases, container/link snapshots, restore/lifetime and invalid selected
elements. GUI instance queries are tested. This is not solid validation, native
surface meshing, placed-input Booleans or completion of remaining Stage 2/3/4 gates.
Checkpoint: FreeCAD `e88c92efaa`, OCCT unchanged `aa6ced5047`; 27/27 migration
and 25/25 compatibility entries pass, including unchanged 35 kernel cases.

Next increment: the mixed recipe has a transactional Qt task editor for operation,
seam tolerance and tracing budget. Real edit/button, preview/cancel, selection,
commit/undo/redo, failed-preview clearing/recovery, accepted save/reopen/re-edit,
foreign transaction guards and document-close cleanup are tested. This advances
editing workflow only; graph/equation tools, broader editing/consumer/history/
snapping support and every unfinished Stage 2/3 gate remain open. The full goal
is not achieved by the restricted mixed editor.
Checkpoint: FreeCAD `f35700d659`, OCCT unchanged `aa6ced5047`; 28/28 migration
and 25/25 compatibility entries pass, including unchanged 35 kernel cases.
Final expanded task-only GUI/fixture checks pass 3/3.

Next increment: native TKMesh preparation meshes planar caps on a private
snapshot, preserving every native seam knot and sharing canonical vertex/edge
sample IDs. Effective implicit wires and cap triangles have opposite boundary
incidences. The OCCT-8 FreeCAD API exposes those transient constraints, preserving
source topology/caches and bound provenance. Two new kernel cases plus a native
CLI test cover both operations, open/closed contours and failure/lifetime guards.
This is preparation for trim-conforming implicit surface meshing, NOT that
surface mesh or solid validation. GUI still shows caps/seams only; every
unfinished Stage 2/3/4 requirement remains in scope. See native-mesh-constraints.md.
Checkpoint: FreeCAD `8a4dd8ef32`, OCCT `f20e7c4b63`; 37 kernel cases,
29/29 migration and 25/25 compatibility tests pass. No completion claim follows
for the implicit-surface mesh or remaining native-solid/integration gates.

Next increment: the native mesher now attaches a field-extracted interior to
the exact shared trim samples with an oriented collar and projected shared-edge
refinement. It checks triangle-wide one-sided distance to the untrimmed field,
opposite paired edges and cyclic vertex links. The opt-in GUI uses the same
cap/surface buffers and picks NativeFace1 semantically; restore, failure recovery
and unchanged cache reuse have actual GUI tests. Three new kernel cases (40
total) include wider multiple loops and scaled/translated operands. This is a
trim-conforming candidate, NOT verified coverage, embeddedness, clipped-field
Hausdorff error or native-solid validity. These Stage 3 gates and all other
unfinished Stage 2/4 requirements remain active. See native-conforming-preview.md.
Verification: 40 kernel cases, 30/30 migration tests and 25/25 compatibility
tests pass. These do not prove coverage, embeddedness or native-solid validity.
Checkpoint heads: FreeCAD `ef5c5f283e`, OCCT `3ca2e7235e`.

Next increment: an explicit native transient-mesh contact audit now checks all
cap/implicit triangle pairs, including pairs sharing node IDs. Exact integer
separators operate on stored binary64 coordinates; allowed common simplices are
not permission for overlaps elsewhere. Limits return unresolved, never clear.
Both operations and closed/open contour fixtures pass the audit through the
FreeCAD API; source geometry remains unchanged. Two new kernel cases (42 total)
include adjacency/crossing, coplanar, scale, precision/resource and bad-input
regressions. This advances mesh embeddedness evidence only. Surface coverage,
clipped-field consistency, native-solid validation and all unfinished Stage 2/4
requirements remain active; GUI previews do not automatically run the audit.
Verification: 42 kernel cases, 31/31 migration and 25/25 compatibility tests
pass, plus a targeted GCC UBSan predicate run. None of these replace field
coverage/clipping or native-solid validity evidence.
Checkpoint heads: FreeCAD `836b609498`, OCCT `72b5a40c8d`.

Next increment: whole-box/face partitions and reverse clipped witnesses now check
two-sided numerical proximity to the mathematical boundary. Independent harmonic/
cap references, missing-component and extraneous-triangle tests extend the kernel
suite to 45 cases; 32/32 migration and 25/25 compatibility tests pass. This is
not directed interval arithmetic, preserved topology or native-solid validity.
Regularity/trim correspondence, topology/reach criteria, native-solid construction,
curved operands and unfinished Stage 4 integration remain required. The full
goal stays active; see native-clipped-coverage.md.
Checkpoint heads: FreeCAD `d267f58f7a`, OCCT `18ed5c0a52`.

Next increment: mesh-independent stratified regularity now covers the complete
box volume/faces/edges/corners with projected-gradient bounds and zero exclusion.
Analytic volume, face, edge and corner negative cases, scaled/translated inputs,
both operations and stored/native snapshot paths extend the kernel suite to 48.
The explicit FreeCAD API preserves source state and rejects unsupported poses/
representations. This is numerical field regularity only, NOT stored trim-wire
correspondence, topology equivalence, reach or native-solid validity. These and
all unfinished Stage 2/4 gates remain required; see native-box-regularity.md.
Verification: 48 kernel cases, 33/33 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `094407d71f`, OCCT `fd9a53d063`.

Next increment: stored native trim graphs now have independent fresh-reference
correspondence checks, with unique continuous curve matches, induced shared
vertex bijections, cap grouping, directed cyclic wire comparison and strict
cap p-curve parameter bounds. Resampling/cyclic starts and shuffled caps pass;
changed math with forged flags, parameter mismatches and limits reject. Four new
kernel cases bring the suite to 52. This is graph correspondence, NOT entire
surface isotopy/reach or native-solid validity. Those and all unfinished
Stage 2/4 gates remain required; see native-trim-correspondence.md.
Verification: 52 kernel cases, 34/34 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `6a24569e8d`, OCCT `ec71be2ccd`.

Next increment: whole-box field-to-nodal-linear homotopy now checks shared
increasing field-gradient directions across incident tetrahedral pieces, with
separate true box-face/edge restrictions. The transient reference reports
component Euler characteristics, boundary loops and manifold incidences/links.
Hidden components missed by coarse nodal signs, critical strata and exhausted
budgets remain unresolved. Five new kernel cases bring the suite to 57; native
CLI adds both operation/contour fixtures, restored provenance, lifetime and
resolution-32/64 topology agreement on the larger edge-crossing fixture.
This is numerical sufficient-condition evidence, not directed intervals,
stored-trim/cap or preview equivalence, accuracy qualification or native-solid
validity. Those relations, shell construction and every unfinished Stage 2/4
gate remain required. See native-box-topology.md; the full goal stays active.
Verification: 57 kernel cases, 35/35 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `9874d2e306`, OCCT `3f9aa48bcf`.

Next increment: the field/linear homotopy reference now has shared retained box
caps, closed-component incidences/cyclic vertex links and tetrahedral material
connectivity. Boundary shells are attached to retained volume regions rather
than guessed from signed volume: cavity shells share the outer shell's region,
while disconnected islands have separate regions. Three new kernel cases bring
the suite to 60, including complementary reference volumes, full/empty regions,
source immutability, limits and an exact contact audit on a cavity reference.
Native CLI independently checks buffers/Euler/volumes, both operations/contour
fixtures, restore/lifetime/guards and two-cavity grouping. These are mathematical
region reference buffers, NOT native trim/cap correspondence, CAD shells/solids
or accuracy-qualified field volumes. Native correspondence/construction and all
unfinished Stage 2/3/4 requirements remain active; see native-region-topology.md.
Verification: 60 kernel cases, 36/36 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `7351987bdb`, OCCT `9ee814feb0`.

Next increment: stored conventional cap regions now attach bijectively to closed
reference cap/shell/material components using strict common retained F/L points,
actual cap classification and clearance beyond fresh seam uncertainty. This
requires the independent graph and region-reference prerequisites, not equal
counts or source verification flags. Two new cases bring the kernel suite to
62, with both operations/contour fixtures, restore/immutability, multiple regions,
cap reordering and limits; forged math/bounds fail before attachment. Native CLI
also independently checks Part cap/edge distances and snapshot lifetime.
Complete trim-wire/implicit-face attachment and native shell/solid construction
remain required, as do curved operands and all unfinished Stage 2/3/4 gates.
See native-cap-attachment.md; no full-goal completion follows from cap mapping.
Verification: 62 kernel cases, 37/37 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `81cf92e7da`, OCCT `2e5bc37269`.

Next increment: private complementary cap construction and dual cap attachment
now identify contour arcs by physical side, retained/complement cap-region pair
and ordered box-root anchors. Every native/reference arc must match bijectively,
and complete signed cyclic wire sequences must agree. Closed contours use winding
area for direction, not arbitrary vertex anchors. Three new cases bring the
kernel suite to 65, including both operations, three-wire open fixtures, multiple
holes on one cap, separate surface components, restored provenance and limits.
Resampled curves/cyclic wire starts pass; forged math fails the prerequisite.
Native CLI verifies both operation/contour fixtures, complete mappings, record
immutability, restore/lifetime and two-hole/two-component queries.
This attaches trim boundaries, NOT the whole native implicit face or CAD shells/
solids. Empty/enclosed components and a component-restriction/splitting policy
remain necessary, along with curved operands and every unfinished Stage 2/3/4
gate. See native-trim-attachment.md; the full goal remains active.
Verification: 65 kernel cases, 38/38 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `88253649f0`, OCCT `ee9f07f4a2`.

Next increment: whole exact field faces now attach to the field/linear reference.
Disconnected components split only across checked F/L-zero-free axis planes;
their native wire geometry must fit the resulting domains. Empty field faces
are omitted. Actual native shells group copied caps and exact field faces by
reference boundary/material identity; native opposite edge uses, vertex-germ
cycles, connected face graphs and field-aware Euler characteristics are checked.
Three new kernel cases bring the suite to 68, covering both operations/open and
closed fixtures, separate components/limits, enclosed cavities and full/empty
regions. Native CLI exercises owned handles/faces, local region classification,
restore/lifetime, genuine split domains and rejection guards. A Part constructor
conversion moved inside its exception boundary after the unsupported-capsule
test exposed an escaped C++ TypeError; both ABI builds test ordinary invalid
inputs and valid/default construction.
These are actual native shells with topology checks, NOT geometrically validated
solids or generic Part shapes. Geometric/solid validation, general restrictions
for non-axis-separable components, curved operands, shell/solid property
persistence and all unfinished Stage 4 requirements remain active. See native-shells.md.
Verification: 68 kernel cases, 39/39 migration and 25/25 compatibility tests pass.
Checkpoint heads: FreeCAD `ee951e3c78`, OCCT `adeac78d8c`.

Next increment: the restricted native solid factory now adds actual cap coverage
in both directions and bounds 3D edge/vertex deviations, alongside whole-field
attachment/native topology and maximum stored tolerance checks. Only then are
actual solids constructed by material region. A private spatial segment tree
preserves both distance and parity queries while keeping the open-contour case
within the unchanged work budget. Five new kernel cases bring the suite to 73;
the full isolated kernel suite passes. FreeCAD exposes owned build/inspect/
classify solid snapshots, not Part shapes; CLI lifetime/restoration/negative
tests pass. Whole-boundary validation is explicitly numerical implicit-aware
tolerance validation, NOT formal intervals or generic UV BRepCheck/BOP.
The focused Implicit Modelling workbench also creates editable native 10 mm cube
gyroids with saved dimensional expressions and actual GUI regression coverage.
That simple field command is not yet the trimmed/solid CAD workflow. Curved
operands, general component restriction, solid-property persistence, semantic
vertex picking/snapping/history and remaining consumer/GUI gates still prevent
completion of Stages 2–4. The full resumed goal stays active.
Verified checkpoint: OCCT `b032b19ae2`, FreeCAD `94175dd569` (workbench commit
`93a2bb06ac`); **73 kernel cases**, **40/40 migration**, **25/25 compatibility**
passed. These tests qualify the documented restricted increment, not the full goal.

Next increment: the mixed native property now exposes all Edge/Vertex subelements
from shared OCCT topology, without welding coordinates or promoting polyline
poles to vertices. Stored edge order and forward endpoint identity define vertex
indices. The renderer shares seam/edge alias nodes, draws conventional boundary
edges/actual point markers, and supplies exact stored-point extraction with
once-applied rigid placements. Camera/pixel picks, native selection SubObjects,
instance vertices, mapped links, restoration/visibility/failure clearing and
cache reuse are covered. Standard BRep vertex text rounding is tested against
machine-scale reserves with exact endpoint identity, not disguised by snapping.
The focused workbench adds an explicit native-boundary demo, separate from the
default simple field gyroid. This advances semantic topology selection only;
integrated snapping/history, solid property persistence, curved operands and
every other unfinished Stage 2–4 gate still prevent completion of the full goal.
The mixed surface also uses analytical field-gradient normals for smooth shading,
with cap normals/creases separate and no geometry/validation-policy change.
Final verification: 41/41 OCCT-8 migration and 25/25 compatibility tests passed,
including the unchanged 73 kernel cases. These establish the documented mixed
selection/display increment, not completion of the overall goal.
Checkpoint: FreeCAD `9a154a3f91`, OCCT unchanged `b032b19ae2`.

Next increment: explicit solid topology schema 1 now restores actual component
field faces, source-wire assignments, shared caps/edges/vertices and shell/material
relationships without numerical rebuilding. Restored qualification flags and
shell/solid Closed flags stay false; structural graph checks do not replace the
independent field/topology/geometry pipeline. Both operations, multiple solids,
cavity shells, ownership, corruption, locale and source cache/flag preservation
are covered. FreeCAD exposes owned codec/source APIs; its existing boundary
property and Part correctly reject these solid snapshots. Dedicated solid
geometry properties/owners, FCStd integration and all remaining Stage 2–4 gates
remain required. The full goal is not achieved by this codec prerequisite.
Verified checkpoint: OCCT `0e6377579d`, FreeCAD `61f412c1fe`; 76 kernel cases,
42/42 OCCT-8 migration and 25/25 compatibility tests passed.

Next increment: a dedicated C++ solid ComplexGeoData property and native document
owner now expose actual Solid/Shell/Face/component/edge/vertex topology with a
distinct mapped-name namespace and FCStd payload. Restore does not numerically
rebuild or trust saved qualification flags. Runtime transactions retain owned
snapshots; source-error invalidation preserves the solid representation type.
Tests cover separate components/cavities/full/empty, mismatched property types,
content/copy/FCStd corruption, mapped references and rigid container/link paths.
Whole-region classification explicitly covers the source material union;
selected SolidN classification refuses rather than silently using that union.
This closes a restricted solid document-property gate, not the end-to-end solid
GUI/live-dependency workflow. Curved operands, general restrictions, default
gyroid degeneracies, snapping/history and broader consumers remain required.
The full through-Stage-4 goal stays active. See native-solid-property.md.
Verified checkpoint: FreeCAD `46bb773deb`, OCCT unchanged `0e6377579d`;
43/43 OCCT-8 migration and 25/25 compatibility tests passed, including 76 kernel
cases. Existing GUI regressions protect the shared owner refactor; solid-specific
GUI rendering/picking is not implemented or claimed by those tests.

Next increment: a live NativeSolidFeaturePython controller now links a native
boundary through a global-scope source property, reuses unchanged actual topology,
checks source/tolerance consistency and builds new qualified results on edits.
Unchanged FCStd restore/recompute does not numerically rebuild or recertify saved
topology. Corruption requires explicit repair; source failures/budgets clear the
property, diagnostics and view. Followed/independent output placement respects
container coordinates without moving upstream operands.

The new renderer uses actual result solid/shell/face relations, individually
pickable field components, actual ComplexGeoData edges/vertices and native seam
aliases. Display triangles must fit exactly one saved component domain; preview
failure is separate from authoritative solid qualification. Workbench commands
expose a supported demo and selected-boundary construction. Default Add Gyroid
remains a simple field. Camera/visibility caches, real ray/pixel picks, rotated
output links, two components, full/empty results and saved unverified views are
covered by separate live-workflow tests. These do not establish general source
instances, snapping/history, default trim degeneracies, curved/general operands,
richer editing or broader consumers. All unfinished Stage 2–4 gates remain active.
Final full regression passed 45/45 OCCT-8 migration and 25/25 compatibility
tests, including unchanged 76 kernel cases. This qualifies the documented
restricted live-solid increment, not completion of Stage 4.
Checkpoint: FreeCAD `8bdaff16bd`, OCCT unchanged `0e6377579d`. Final focused
GUI/runtime rerun also passed 3/3 after the primary viewport-capture adjustment.

Next increment: exact quarter-period identities and checked local corner
neighborhoods distinguish the default gyroid's isolated contacts from its six
split material cones. A local query explicitly separates closed inequalities
from closure-of-interior regularization; it never changes current Boolean or
whole-solid validation policies. Nearby coordinates, unknown zeros, tangent
coordinate directions and exhausted precision do not receive guessed topology.
The existing default native trim builder and strict regularity checks still
reject. This supplies a necessary corner model, not the pending plane tracing,
shared corner roots, nodal-zero reference, actual attachment or solid workflow.
Every unfinished Stage 2–4 requirement remains active.
Verification: 79 kernel cases, 46/46 OCCT-8 migration and 25/25 compatibility
tests passed; the refreshed OCCT-7 facade guard also passed 1/1. These establish
the documented local model only, not support for default whole-box trimming.
Checkpoint: OCCT `27ba200574`, FreeCAD `b79fbbe49d`.

Next increment: explicit lattice-node plane tracing now resolves all six default
cube-face rectangles with three open curves/two isolated contacts per face.
Exact grid identity, whole-edge endpoint monotonicity and signed cell cones
handle corner/interior zeros without welding. Rounded affine identities and
unknown zeros remain unresolved. Isolated point contacts are preserved rather
than silently treated as curves or omitted. Identity/coordinate-plane limits
are explicit; existing builders/worker retain strict mode. The FreeCAD API is a
transient mathematical section query, not native trim subelements or a solid.
Independent analytic coverage, graph/point cases, six-face incidence, refusal,
ownership and restore tests pass. Final regression: 81 kernel cases, 25/25
compatibility and 47/47 OCCT-8 migration. Shared cross-face native vertices,
box roots/cap cycles, corner-aware reference/attachment/material persistence and
all unfinished Stage 2–4 requirements remain necessary. The full goal stays active.
Checkpoint: OCCT `6e3876f47d`, FreeCAD `000e83bba2`.
