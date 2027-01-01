# Technical roadmap

## Linux distribution

The [calendar release workflow](TRY_IT.md#package-the-linux-appimage)
builds and tests the AppImage from source. The [README](../README.md)
walks through the first gyroid, repeats and Part extrusion.

## Milestone 117 — BIM-enabled Linux preview

- [Run the AppImage](TRY_IT.md#run-the-linux-appimage) or
  [package the matched build](TRY_IT.md#package-the-linux-appimage).
  The x86-64 preview includes the native OCCT 8 kernel, BIM, FEM, CAM
  and Assembly. The separate BIM-free test copy is retired.
- [Follow the combined tutorial](gyroid-tutorial.pdf) from the first
  gyroid to a 2 mm Part extrusion on a flat cap. All four models ship
  in the image. Direct extrusion of curved field faces remains open.
- [Validation and limitations](HANDOFF.md#milestone-117--bim-enabled-linux-preview)
  cover the 21 workbenches, editing, geometry, BIM, restart and
  packaging checks. Further portability work includes another Linux
  distribution, dedicated GPU testing and compatible IFC and SHP support.

## Milestone 116 — Faster repeating gyroids

The [illustrated PDF tutorial](gyroid-tutorial.pdf) and
[editable models](../examples/gyroids/README.md) walk through the
one-object GUI workflow from one unit to 8,000.

The [tree editing follow-up](HANDOFF.md#tree-editing-follow-up-to-milestone-116)
checks that double-clicking a new or reopened **Gyroid boundary** opens
the preview editor and that accepting an edit adds one undo step.

The [native repeat guide](periodic-gyroids.md) covers the supported
whole-period boxes, performance measurements and geometric limits.
The default 10 mm cube accepts a 1 mm period for 1,000 periods or a
0.5 mm period for 8,000 at level zero. The 20 mm cube also accepts
8,000 periods at a pitch of 1 mm. Each gives one editable, validated
solid within 0.1 mm. At level 1.49 and a 2 mm period the 10 mm cube
gives 1,000 detached solids in Cut or 1,000 cavities in Common.

OCCT reuses a certified section, joins its internal seams, constructs
only the exterior caps and integrates repeated material with whole-model
volume bounds. The kernel and display perform separate contact checks on
their own coordinates. The task panel can commit a checked preview without
reconstructing the surface. Revisiting an identical gyroid recipe can reuse
the result still held by undo history. The original work limits still apply.

## Full Linux build follow-up

The [workbench activation check](TRY_IT.md#check-the-full-build) covers the
standard Linux build with Implicit Modelling. The earlier BIM-free test
copy passed the desktop OpenGL check and reopened all eight Stage 4 examples.
Optional checks remaining for the BIM build include IFC with an OCCT-compatible
IfcOpenShell and SHP with pyshp. See the [local build notes](HANDOFF.md#local-full-build-2026-12-30).

## Milestone 115 — Stage 4 FreeCAD integration

The [integration guide](stage-4-freecad-integration.md) covers the
supported native boundaries and solids. The [acceptance matrix](stage-4-acceptance.md#stage-4-verification)
links each requirement to its test. The scope includes the following work.

- **Document storage.** A typed geometry property holds the shared native
  topology. Reopen verifies the graph against the authoritative field and
  conventional operands. Recipe-only files migrate on the next save.
- **Editing.** Double-click to preview, cancel or commit one undoable edit.
  References follow unambiguous element identities and stop resolving when
  their meaning is lost. Recompute withdraws stale outputs.
- **Workbenches.** Draft snaps to placed elements, Measure reads supported
  subelements and Part can use a linked conventional reference. Further
  [material Booleans](stage-4-freecad-integration.md#choose-a-boolean) use
  qualified carriers and field equations. Mesh can request a detached preview.
- **Selection.** Hovering and clicking identify the same native element.
  The viewport distinguishes each placed instance, even when the source
  is hidden. Expand one face, edge or vertex to its [shell or solid](stage-4-freecad-integration.md#pick-one-solid-or-shell).
  Hiding a layer retires its selections. Hiding and showing the complete
  object preserves them.
- **Placements.** Nested Parts and rigid links carry measurements, references
  and geometry in the selected frame. Incompatible links and unsupported
  consumer requests fail explicitly.

Try `bash tools/launch_demo.sh --native-references` and
`bash tools/launch_demo.sh --native-material`. These use the matching
OCCT 8 FreeCAD build. The older standalone engine and Python addon
remain separate.

## Milestone 114 — Stage 3 native solids

The supported inputs passed the Stage 3 acceptance checks on 2026-12-28.

[Native solids](stage-3-native-solids.md) use the Stage 2 equations and shared
seams. Choose **Build Solid** on an editable gyroid or a supported mixed trim.
Each material region has one OCCT solid, its exterior shell and any cavities.
FreeCAD exposes the solid and shell counts, geometric bounds, material volume
interval and individual field-aware queries. A failed check clears the
result. The default 10 mm gyroid encloses 500 mm³. Changing its level to
1.42 gives eight detached solids in Cut and eight cavities in Common.
A [5 mm period and level 1.49](stage-3-native-solids.md#two-periods-along-each-axis)
produce 64 solids or 64 cavities in the same box.

The [verification record](stage-4-acceptance.md#stage-3-verification) covers
the native graph, seam correspondence, embedding, enclosure, ownership,
classification, volume and rejection paths. The 0.1 mm geometric budget
includes the display upload. A separate volume tolerance controls interval
width in mm³. Stage 3 files store a recipe that rebuilds and requalifies
the result. Stage 4 adds the versioned topology record.

Run `bash tools/launch_demo.sh --native-gyroid --solid`. Replace
`--native-gyroid` with `--native-trim` for a cylinder or `--native-plate`
for a drilled plate. The checked result is for field-aware consumers.

## Milestone 113 — Stage 2 native geometry

The supported field and carrier families passed the Stage 2 mixed-topology
checks on 2026-12-27.

[Native mixed boundaries](stage-2-native-geometry.md) share OCCT edges and
vertices across field patches, planar caps and curved conventional faces.
Common and solid-first Cut support multiple material regions, nested wires,
convex polyhedra, selected analytic surfaces of revolution and drilled
carriers. Explicit point and circle contacts are separate from regular
material. Ambiguous intersections fail with a diagnostic. The 0.1 mm
budget includes the uploaded display. See the [acceptance matrix](stage-4-acceptance.md#stage-2-verification)
and [measurements](stage-2-native-geometry.md#reference-measurements).

The [primary workbench action](implicit-modelling-workbench.md) creates a
single editable, selectable gyroid boundary. The earlier solid factory
retains its four linked objects in the same menu. A conventional cylinder
can now participate in a live boundary via the standard Part commands.
The [close-sheet tests](stage-2-native-geometry.md#near-a-change-in-topology)
verify distinct patch identities near a gyroid saddle. **Show Contacts**
exposes isolated points and circles separately from material topology.
The [level sweep](../tests/freecad_occt8/trim_sweep.py) compares both
material signs with analytical edge roots and checks unresolved cases.
The [reference test](../tests/freecad_occt8/trim_reference.py) checks
uploaded geometry in both directions and independently classifies samples
on six additional curved and drilled carriers. It also checks the physical
intersection chains after changing the parameter seam of a tilted solid.
The GUI checks actual Coin buffers, layer visibility and native Draft snaps.
Run `bash tools/launch_demo.sh --native-gyroid` to try the one-object model.

### Next stages

- **Stage 5** covers exchange and manufacturing validation. It will need
  its own acceptance tests for conversion, topology, error budgets and
  round trips. No current export carries the native material guarantee.
- **Stage 6** covers larger models, performance and field design tools.
  Milestone 116 covers whole-period gyroids on aligned boxes for selected
  levels. Further work includes partial periods, curved stock, other unit
  cells, field design tools and reducing memory as the output grows.

The reports below describe earlier milestones. The Stage 2, 3 and 4
guides and the repeat guide above define current support.

## Milestone 112 — sphere point contacts

`BRep_ImplicitSphereOps::ClassifyContact` uses exact product sums on binary64
inputs to distinguish internal and external tangencies from ambiguous gaps.
`TangentBoolean` preserves an isolated native contact vertex, regularized
Common, Fuse or Cut boundaries and face provenance. The original `Boolean`
still rejects tangencies. A point-only Common has no volume faces. Touching
shells can be non-manifold. The linked OCCT harness passed all eight sphere
tests. The matched FreeCAD API exposes `ImplicitOCCT.sphere_contact`.
See [sphere operations](native-sphere-operations.md).

## Milestone 111 — asynchronous cylinder viewport

The opt-in cylinder view submits frozen records to the shared worker. GUI timers
coalesce changes and check generation, visibility, source record and resolution
before publishing Coin buffers. Hidden views cancel work. Restored geometry
still needs explicit qualification. The matched runtime and GUI cylinder tests
passed 3/3 including rapid resolution edits, cancellation on hide, pending
close, native picks and undo/redo. Next cover deletion and undo during active
work, then live operand editing. General mixed Booleans, reference history and
downstream consumers remain open for Stage 4.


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

[Cylinder surface preview](native-cylinder-preview.md) now renders shared-trim
cap/side/field triangles with analytic normals and native face/edge/vertex picks.
Its global surface distance remains unverified. Certified display coverage,
background requalification, live editing and broader integration remain next.

Qualified cylinder snapshots now supply shared native endpoint/curve samples
for display, with actual CAD vertices and bounded circle chords. The next gate
is a trim-conforming field/cap/side surface cache using those boundaries, followed
by rendering and semantic viewport picks. No surface display completion is claimed.

[Cylinder document geometry](native-cylinder-document.md) now has a dedicated
property/GeoFeature, FCStd graph persistence, unverified restore and explicit
requalification with undo/redo. GUI tree ownership is tested. Trim-conforming
surface display, background jobs, face picking and live source editing remain
required; this does not complete Stage 4.

Restored cylinder solids now undergo fresh bounded-volume qualification on the
same stored graph, and can be re-exported without serializing certificates.
Dedicated document/property/FCStd, trim-conforming display and live GUI workflow
integration remain next. Restored material queries and broader kernel gates stay open.

Restored cylinder graphs now have an owned boundary-geometry qualification
result combining fresh topology, material regions, actual-mask domain and
declared tolerances. The original loaded owner is unchanged. Fresh volume/solid
qualification and live document/display/GUI integration remain next.

Stored cylinder-side material regions now have a complete oriented periodic
UV graph audit with fresh field and curve bounds. Combined stored geometry,
tolerance/ownership and volume/solid requalification remain next before live
document/display/GUI integration. Loaded flags remain unqualified.

Stored full-disk cap revalidation now recomputes end-disk material signs and
checks the actual cap's plane, complete circular trim and outward orientation.
The retained cylinder chart/region, combined geometry/tolerances and restored
volume/solid qualification remain next; loaded owners still have false flags.

Stored seam reverse coverage now uses a pure axial field cover and monotone
single angular winding, bounding every full-cylinder-side zero against the
unchanged stored seam. Retained conventional regions and material orientation
remain the next revalidation gates before restored solid qualification and GUI.

Stored implicit seam proximity now has directed spatial bounds to unrestricted
primitive gyroid zeros and cylinder/source-mask-constrained axial witnesses.
Reverse coverage and retained material regions remain open revalidation gates; loaded solids
remain unqualified. This does not complete document/GUI integration.

Stored cylinder curve consistency now has an explicit whole-interval audit of
3D edges versus conventional face p-curves. It preserves unverified field/solid
state. Field seam and material-region correspondence for the stored graph remain
the next revalidation gates before document/GUI integration.

[Cylinder graph persistence](native-cylinder-persistence.md) now restores actual
shared native topology through explicit bounded IO and a distinct FreeCAD owner.
Geometry/volume/solid certificates are cleared. Stored-graph revalidation,
trim-conforming display, document property/lifecycle and general mixed Boolean
support remain required before Stage 4 completion.

[Native planar cylinder cap regions](native-cylinder-caps.md) now build actual
oriented/nested faces, sharing root vertices and bounded field seams with analytic
circle edges. Both material signs, holes and native face validity are qualified.
Cylinder-side retained regions, implicit-face assembly, solids and their full
FreeCAD lifecycle remain required.

Constrained end-cap disk queries now retain open contours and closed interior
loops using accepted plane cells and shared circle-root identities. Uncertain
attachments and critical contacts refuse the whole cap batch. Native cap-cycle
orientation/nesting, edge/face construction and solid qualification remain open.

An explicit native cylindrical field-domain restriction and schema-3 single-face
persistence now preserve radial/height masks through query/copy/placement/I/O.
This supplies the storage predicate for future clipped faces, not cap/trim
topology or cylinder Boolean solids.

[Native cylindrical section queries](native-cylinder-sections.md) now trace
finite open/full-turn curved patches against gyroids with curvature-aware bounds
and canonical periodic graph seam identity. Detailed results retain owned cap
root vertices, brackets and curve endpoint IDs. Analytic boundary-circle edges
reuse those vertices with separate sign and orientation checks. Later work
added [qualified full-disk cylinder solids](native-cylinder-solids.md).
The [Stage 2 builder](stage-2-native-geometry.md) constructs cap regions and
curved trim topology for more general intersections. Solid qualification of
these additional boundaries belongs to the Stage 3 gate.

[Standard Part Boolean dispatch](native-part-booleans.md) now opens a cancellable
native workflow for primitive gyroid/box Common and box-minus-field Cut, with
one undo step for source, solid and visibility. Native-solid composition, Fuse,
curved operands and general mixed BOP remain open.

[Restricted mathematical-face Near snapping](native-face-snapping.md) now uses
an OCCT bounded local normal-foot/sign-bracket query and respects explicit native
domains. Planar cap snapping respects trim holes and boundaries. Real Draft face
picks are qualified; general boundary/global nearest queries, intersection snaps,
surviving references and broader Stage 2–4 gates remain open.

[Draft native snapping](draft-native-snapping.md) now consumes stored topological
vertices and finite-edge endpoint/midpoint/nearest candidates through a core API.
Actual Draft viewport picks and Line creation are qualified. Native-face and
intersection snapping, surviving references and broader consumers remain open.

## Route to the default native gyroid workflow

The [acceptance plan](stage-4-acceptance.md) uses six stages. The earlier
solid workflow below is available through **Add native gyroid solid**.
The primary toolbar action now builds a Stage 2 boundary.

[Live build feedback](native-build-feedback.md) now exposes pending, failure,
dirty-input and unverified states in the tree and View properties for mixed
sources/native solids. Whole-object selection survives rebuilds; old subelement
references are still discarded. This presentation layer does not broaden kernel
operand support or certify display meshes.

[Live input instances](native-input-instances.md) now cover same-document whole
links, nested aliases and translated box/container inputs, including staged
creation, background movement and shared-target edits. Effective field placement
must remain identity; scale, curved operands and broader transforms remain open.
Native boundary persistence now retains exact binary64 vertex coordinates so
decimal translated corners survive private cloning and native-solid construction.

1. Explicit [clipped-boundary coverage for regularized corners](native-corner-coverage.md)
   now checks both directed distance bounds against the restricted field face
   and retained planar caps. The [opt-in checked display](native-checked-display.md)
   consumes fresh same-buffer evidence, including binary32 upload error and
   exact contacts. Closed meshes alone do not establish coverage.
2. Qualify broader source-parameter edits, task editing, failure invalidation,
   save/reopen and undo/redo for that native-solid workflow.
   The [solid task editor](native-solid-editor.md) now covers operation and build
   settings, independent geometry depth, transaction/failure recovery and restore;
   broader field/dimension/link editing and scheduling remain.
   [Background solid jobs](native-solid-jobs.md) now provide cooperative kernel
   cancellation, bounded native execution and guarded owner publication. The
   creation dialog now polls/cancels jobs and reuses their initial display buffers;
   editor Apply/OK now batch affected solid builds with guarded group publication.
   Ordinary GUI property recompute now has an opt-in guarded worker path with
   undo/transaction/lifecycle tests. GUI-created boundaries and solids now enable
   background recompute by default, preserving existing documents/factory behavior.
   The [boundary-job backend](native-boundary-jobs.md) now prepares private source
   topology with cancellation; GUI source recompute now adopts it through an
   opt-in guarded source-to-solid pipeline. Task panels now stage source and solid
   jobs in one owned transaction. GUI boundary creation also stages private work;
   everyday native-solid primitive exposure and broader inputs remain.
   Display-only jobs now run the checked calculation with coverage/audit
   cancellation on the shared native worker. Checked views now coalesce jobs,
   guard generations/settings/live sources and cancel on hide/deletion/closure;
   actual GUI lifecycle and solid-batch priority tests pass. Unchecked cache misses
   now share that scheduler too. Broader scheduling remains open; conversion and
   Coin upload use the GUI thread.
3. The primary workbench toolbar now exposes the restricted native gyroid
   workflow, with actual boundary topology and transient field rendering.
   Broader edit/selection families and display qualification remain separate.

These steps deliver the requested everyday native gyroid experience. They do
not finish Stage 4 by themselves: curved conventional operands, general mixed
dispatch, snapping, surviving-element history and cross-workbench consumer
contracts remain acceptance requirements. Display tessellation is expected,
as for conventional CAD surfaces; its triangles are not native CAD faces.

## Capability status by development milestone

| Capability | Status | Representation / accuracy |
|---|---|---|
| Stage 2 native mixed boundaries | Linked kernel, FreeCADCmd and interactive GUI | Shared topology, curved carriers, components, history, enforced 0.1 mm display budget and live recipe rebuilds |
| Live native-solid task editing | Staged build controls/shared source operation and independent geometry depth | Owned Apply/OK/Cancel, legacy fingerprints/migration, larger model at 0.1 mm and exact translated-box inputs; broader field/link editing and scheduling remain |
| Same-buffer checked native-solid display | Opt-in FreeCAD API/background view jobs | Binary32 upload displacement, both proximity directions, exact rounded-coordinate contacts, guarded upload, cancellation and fresh restore; source-local only, separate from native-solid validation |
| Corner-aware clipped proximity | Explicit native API supports both default operations at 0.1 mm | Fresh derivative-cone exclusions, retained cap-corner witnesses and exclusion-aware root slabs; separate report, not automatic GUI certification |
| Corner-aware transient mesh/live display | Both default operations render through opt-in live native solids | Canonical shared corners, odd grid, exclusion checks, exact contact audit and GUI picks; GUI coverage integration/default command and broader Stage 2–4 gates remain |
| Corner-aware native solids and topology I/O | Both default operations qualify at 0.1 mm and persist actual restricted solids | Fresh implicit-aware topology/cap/tolerance gates; schema 2, unverified restore, independent geometry depth; mesh/view/default-GUI and broader Stage 2–4 gates remain |
| Corner-aware native cap geometry | Both directed coverage bounds support regularized side closures | Exact retained-corner witnesses and monotone empty-cell proofs; 0.1 mm target, no topology/solid/default-GUI promotion |
| Corner-aware whole native faces/shells | Default Common/Cut build genuine field-backed native shells | Actual restrictions and reference-grid/separator propagation; edge uses/vertex links/Euler checked; solid qualification is separate, mesh/view/default-GUI gates remain |
| Native corner face-domain restriction | Regularized face queries exclude both isolated zero contacts | Checked uniform-cone neighborhoods, owned/placed queries and explicit persistence; solid qualification is separate, mesh/view/default-GUI gates remain |
| Corner-aware directed trim cycles | Default native wires attach to the dual-cap/material reference | Canonical corner vs edge-root anchors, full oriented cycle bijections and component labels; whole-face/shell/solid qualification is separate, mesh/view/default-GUI gates remain |
| Corner-aware stored graph/cap attachment | Default native graph and all cap regions match fresh math/reference | Fixed-corner homotopy precondition, curve/p-curve bounds and strict common witnesses; cycle/whole-face/solid checks are separate, mesh/view/default-GUI gates remain |
| Closed corner material reference | Default cube caps/grouping resolve for both operations | Shared surface/cap corners, strict-volume connectivity and contact separation; not stored native attachment, solid validity or .1 mm geometry certification |
| Whole-box corner homotopy/reference | Default cube resolves under explicit corner policy | Shared exact corner IDs and separate point contacts; 2-D reference only, native face/shell/solid qualification is separate; mesh/view/default-GUI gates remain |
| Regularized corner region queries | Native physical-distance classification and placed/restored owner tests | Checked retained corners witness boundaries; Taylor bounds exclude isolated contacts; insufficient separation remains unresolved, no solid/topology qualification |
| Corner-aware topology persistence | Native schema 2 and existing FreeCAD property/FCStd path | Policy/contact identities and shared graph retained; bounds unverified on restore; solid codec/qualification is separate, mesh/view consumers still guarded |
| Default gyroid native trim graph | Explicit corner-regularized native boundary for both operations | Shared edges/corners, checked caps, persistence and excluded-contact metadata; native solid extension is separate, mesh/view/default-GUI integration still required |
| Lattice-node plane sections | Default cube's six faces resolve with explicit exact-node mode | Shared grid-node identity, bounded curves and separate isolated contacts; native trim graph handled separately, no solid qualification from tracing alone |
| Default gyroid corner model | Checked local lattice identities and inward derivative cones | Closed versus regularized local material is explicit; whole-reference/trim/shell/solid extensions are separate; mesh/view/default-GUI gates remain |
| Native solid property/FCStd owner | Implemented in OCCT-8 native module | Actual solid/component topology, typed property, immutable transactions and unverified restore |
| Live native-solid workflow | Restricted source-driven feature and component-aware GUI | Actual semantic solid/shell/face/edge/vertex selection, global source link and independent/followed output placement; broader operands/snapping/history/consumers still required |
| F and analytical gyroid gradient | Implemented | Double precision |
| Numerical-gradient fallback | Implemented | Centered finite difference |
| Normal | Implemented | Normalized gradient; undefined at critical points |
| Point classification | Implemented | Explicit negative/on-surface/positive result with caller tolerance |
| Surface projection | Standalone and native graph APIs implemented | Local constrained stationary solve; no global nearest-point certificate |
| Ray intersection | Standalone and native graph APIs implemented | Domain-clipped sign sampling and refined brackets; tangencies/thin features may be missed |
| Bounded surface visualization | Implemented | Marching-tetrahedra cache |
| FreeCAD editable feature | Implemented and runtime-tested with FreeCAD 1.1.4 | Python feature + retained Coin nodes |
| Native FreeCAD field graph | Implemented and command-line runtime-tested | C++ feature, primitives/Booleans/transforms, versioned JSON persistence |
| Native graph surface extraction | Implemented and command-line runtime-tested | Indexed uniform-grid tetrahedra, shared refined roots, gradient normals; no boundary caps |
| Native graph GUI view provider | Implemented and fork-GUI-tested | C++ retained scene nodes, placement, restore and workbench commands |
| Octree sampling | Implemented | Conservative empty-space pruning, common finest surface cells |
| Native batches | Implemented | Scalar batch API and cached compiled graph |
| Spatial controls and smooth unions | Implemented, tested | Constant/linear scalars, variable level-set bands, polynomial smooth min; no automatic dimensional checking |
| Live document composition | Implemented and native command-line/GUI tested | Source links, rigid placements, signs, band/offset and direct Part dispatch |
| Python extraction cancellation | Implemented and runtime-tested | Atomic one-shot token, GIL released during native extraction |
| Background viewport extraction | Implemented, opt-in and GUI-tested | One worker, request coalescing, cancellation and checked main-thread uploads |
| Viewport field probe | Implemented, GUI-tested | One-shot selected-field ray query; not integrated semantic selection |
| Sampled extraction diagnostics | Implemented | Vertex/centroid/edge residuals and edge-incidence checks; not a solid/error certificate |
| Field-bound refinement | Implemented | Doubled global grids until triangle-wide Lipschitz field bound meets target or explicit limit; coverage unverified |
| Plane intersection | Implemented | Marching-squares tracing with refined F=0 roots on a bounded plane patch |
| Cylinder intersection | Implemented in standalone engine | Refined chart roots and periodic seam joining; tangencies unsupported |
| Rectangular trimming topology | Restricted native gyroid/box implemented; general fields pending | Shared roots, open/closed contour joining and planar cap regions |
| Closed gyroid visualization | Implemented for explicit band/box graphs | Paired-edge regression; no general solid/topology guarantee |
| B-Rep-to-field | Snapshot and live bridge tested | OCCT core signed-distance extension; live Part source or JSON snapshot |
| Mixed field Boolean | Implemented | Sign composition and numerical extraction; no B-Rep result |
| Native gyroid/Part-box boundary | Common/BoxMinusField with regular box-edge crossings and multiple regions | Shared roots/wires/caps; opt-in trim-conforming mesh candidate, not a validated solid |
| Native mixed mesh contacts | Explicit exact binary64 triangle-contact audit | Includes adjacent pairs; limits unresolved; mesh-only evidence, not field/solid validation |
| Native clipped-boundary proximity | Whole box/faces and reverse clipped witnesses at .1 mm | Two-sided numerical bounds with reserves; not preserved topology, directed intervals or native-solid validity |
| Native field-box regularity | Whole volume/face/edge/corner strata, mesh-independent | Projected-gradient lower bounds and corner exclusions; not stored trim correspondence, reach or solid validity |
| Whole-box topology witness | Numerical field-to-nodal-linear homotopy, reference components/Euler/loops | Not stored-trim/preview equivalence, a geometric accuracy bound or native-solid validity |
| Closed region reference | Shared cap/root topology, closed-shell incidences and material-region grouping | Not native trim/cap correspondence, native CAD shells/solids or field-volume accuracy |
| Stored cap-region attachment | Bijective common-retained-point matching beyond fresh seam uncertainty | Not complete trim-wire/implicit-face attachment or native-shell/solid validity |
| Dual-cap trim-wire attachment | Retained/complement cap pairs, ordered roots and complete directed wire cycles | Not whole implicit-face component attachment or native-shell/solid validity |
| Genuine native shells | Exact field faces, checked zero-free component domains, native links/incidence/Euler and material grouping | Not whole-boundary geometric/solid validity, general component selectors or Part-compatible solids |
| Native mixed-region classification | Conservative physical-distance separation and cap/root witnesses | Inside/outside/near-boundary/unresolved; independent of preview meshes, not whole-solid validation |
| Native mixed topology I/O | Explicit versioned math plus shared cap/seam/wire graph | Preserves identities/p-curves, no meshes or retracing; restored bounds unverified |
| Native mixed geometry property | C++ ComplexGeoData property and typed GeoFeaturePython owner | FCStd topology, transactions, content transfer and static cross-document copy tested; field graphs and broader consumers not migrated |
| Native mixed subelements/picking | Owned NativeFace/Cap/Seam segments; Coin picking including opt-in surface candidate | Semantic detail paths and Draft vertex/edge/local-face Near snapping; snapshot-local indices, no surviving-element history or general face/intersection snapping |
| Native mixed mapped references | Standard element map from stored snapshot digest; typed-owner stale lookup rejection | Unchanged save/copy/undo and LinkSub invalidation/recovery tested; changed topology invalidates conservatively, no surviving-element history |
| Native mixed subobject extraction | Owned ComplexGeoData from getSubObject and SelectionEx.SubObjects | Selected boundary lines/bounds, once-applied rigid placement and App::Part paths tested; no Part shape, surface sampling, general consumers or App::Link qualification |
| Native whole/rigid link extraction | Owned whole ComplexGeoData; both LinkTransform modes, mapped caps, Part paths and GUI cap ray picking | Same-document restore and external queries with source loaded tested; no arrays, automatic external-file loading, general consumers or placed-operand BOP |
| Placed native mixed-region queries | classifyNative on whole ComplexGeoData, with placement reserves and stretch-adjusted physical bounds/witnesses | Local/container/link snapshots tested; selected boundaries reject; precision exhaustion unresolved; no solid validation or placed-input BOP |
| Native mixed task editor | Standard edit mode, staged operation/tolerance/budget, Apply/OK/Cancel and one owned transaction | Real buttons, undo/redo, failed-preview recovery, accepted FCStd restore and close cleanup tested; no graph/editor/source-link/history completion |
| OCCT-native field-backed face storage/queries | Experimental, isolated OCCT 8.1 tests | No UV surface; explicit unsupported-operation guards; no OCCT 8 handles inside the OCCT 7.9 GUI |
| OCCT-native single-face persistence | Experimental schema 1, isolated OCCT 8.1 tests | Sphere/gyroid, domain, tolerance, placements/orientation; no child topology, mesh, generic B-Rep/OCAF or FCStd support |
| Native sphere-plane trimming | Restricted analytic prototype, tested | Plane predicate + exact circle wire; open patch, no general field trimming |
| Native OCCT implicit-face Boolean | Restricted two-sphere analytic boundary prototype | Shared exact circle, classifications/orientation/source provenance; NOT generic BOP or validated solids |
| Native sphere geometric-bound meshing | Restricted analytic prototype, tested at 0.1 mm | Parameter-interpolation bound; no gyroid meshing, mesh welding or solid validity claim |
| Native gyroid-plane section | Implemented for bounded rectangles, derivative-bound resolved cases | Geometric cell bound, shared roots and explicit unresolved statuses; tangent/singular cases reject |
| Native gyroid Z-split seams | Restricted closed-loop prototype | Opposite authoritative plane predicates, shared approximate seam edges; no open-domain boundaries or conforming surface mesh |
| Native gyroid section GUI | Experimental, worker/GUI/FCStd tested | Native contour previews only, not a trimmed-surface Part object |
| Wholly OCCT-8 FreeCAD | Targeted command-line/Part/Implicit/GUI build and migration tests pass | Library paths audited; generic Part consumers, native trim-topology persistence and broader workbench validation outstanding |
| In-process OCCT-native faces | Experimental OCCT 8 API and opt-in GUI backend; tested | Opaque immutable ownership, placed queries, restricted sphere operations, primitive I/O; no generic Part shape conversion or trimmed-topology persistence |
| OCCT native-boundary GUI examples | Experimental in-tree Python adapter, GUI/FCStd tested | Process-isolated OCCT 8 worker -> OCCT 7 GUI; editable recipes, transient Coin data, no Part handles |
| Local B-spline bridge | Experimental, tested | Native height charts; sampled field/normal validation; open face only |
| STEP export | Local fitted open-face round-trip tested | Whole implicit solid export remains unsupported |

## Earlier plans by subsystem

The user selected **0.1 mm geometric tolerance** and explicitly requested native
OCCT faces. The [native representation/query foundation](occt-native-faces.md)
is now implemented and conformance-tested in rebuilt OCCT 8.1 libraries.
[Restricted sphere trimming, Boolean boundaries and GUI examples](native-sphere-operations.md)
are also implemented. Next native gates are general field-aware consumer/meshing
dispatch and open/domain-side trim topology. [Native gyroid sections and restricted
closed split seams](native-gyroid-sections.md) are now implemented; singular/tangent
resolution and trim-conforming surface meshes remain open. Other gates are
graph/topology persistence, general intersection topology, Boolean
splitting/history. The wholly OCCT-8-linked FreeCAD build is now tested, and
[restricted native gyroid/box boundaries](native-mixed-box.md) add closed-loop
seams, planar caps and live Common/BoxMinusField recipes. Regular box-edge
crossings and multiple cap regions now work. A [conforming candidate](native-conforming-preview.md),
[exact contact audit](native-mesh-contact-audit.md) and
[clipped proximity check](native-clipped-coverage.md) now exist. Regularity/trim
correspondence, topology/reach criteria and native-solid construction/validation
remain open. The [active Stage 4 goal](stage-4-acceptance.md) preserves the
full integration acceptance scope.
A [box-stratified regularity check](native-box-regularity.md) now supplies
mesh-independent gradient/transversality evidence, without validating stored
trim correspondence or closing the native-solid/topology gates.
A [stored trim-graph correspondence check](native-trim-correspondence.md) now
supplies unique edge/vertex matches, directed wire/cap grouping and continuous
curve/p-curve bounds against fresh traces. Whole-surface topology/reach and
native-solid construction/validation remain required.
A [whole-box field/linear homotopy check](native-box-topology.md) now relates
the mathematical zero set to a transient topology reference under numerical
sufficient conditions. Connecting that reference to stored native trims/caps
and constructing/validating native shells/solids remain required.
The [closed region reference](native-region-topology.md) now includes shared
planar caps and attaches boundary components to retained volume regions through
tetrahedral connectivity. Actual native trim/cap correspondence remains required
before native-shell/solid construction; equal component counts are insufficient.
[Stored cap regions now attach](native-cap-attachment.md) by strict common F/L
points, conventional classification and clearance beyond freshly traced boundary
uncertainty. Trim-wire/implicit-face component attachment remains required.
The [dual-cap trim checker](native-trim-attachment.md) now identifies contour arcs
and compares complete directed native/reference wire cycles. Whole implicit-face
attachment/component restriction and actual native shell/solid construction
remain required; trim-boundary mapping is not face-interior validity.
The [native shell builder](native-shells.md) now attaches whole field faces,
splits supported disconnected components at checked F/L-zero-free axis planes,
omits empty field faces and assembles actual native shells with topology checks.
General component restriction policies, geometric/solid validation and the other
unfinished Stage 2/3/4 gates remain required.
The [native mixed geometry property](native-geometry-property.md) now owns and
persists supported mixed topology in FCStd without numerical rebuilding of
unchanged inputs. This is not complete selection, placement or consumer support.
These are not completed by attaching a field to a face. See the
[accuracy policy](accuracy-policy.md); field residuals are not millimetre errors.

Native ray queries and local stationary projection now query fields independently
of viewport meshes, including live mixed fields. A one-shot viewport probe and
sampled mesh-quality command are implemented. These are partial deliveries for
Stages 2–3: integrated semantic selection/snapping, richer editing, truly adaptive
error-controlled extraction and robust chart/intersection work remain open. See
[query contracts](native-projection-and-quality.md). Probes do not provide stable
subelements, and diagnostics do not certify OCCT topology or geometric accuracy.

The latest increments add the native view provider, workbench commands,
conservative octree sampling, batch queries, capped band graphs, cylinder
contours and an OCCT signed-distance core extension used for mixed field graphs.
See [`PROGRESS.md`](PROGRESS.md) for implementation details and verification scope,
and [`HANDOFF.md`](HANDOFF.md) for commands and environment.

The current increment replaces workbench snapshots with document-linked
operations, adds direct Part operands, GIL release/cancellation, and a native
viewport benchmark. These do not complete the manufacturing or OCCT-native face
stages. Remaining work is evaluated by the acceptance gates below.

The subsequent background increment adds opt-in asynchronous viewport extraction
with bounded concurrency, stale-result suppression and safe lifecycle handling.
Full document recompute, source validation and Coin uploads remain synchronous;
global memory budgets and field-aware picking are still open. See
[`background-meshing.md`](background-meshing.md).

Remaining stages:

The [local patch prototype](local-patch-bridge.md) now fits and validates sampled
B-spline faces, with open-face Part clipping and STEP round-trip tests. It does
not complete atlas construction, common boundaries, sewing, solid validation or
native OCCT implicit-face topology.

Global-grid [controlled extraction](controlled-extraction.md) now uses conservative
triangle-wide field bounds with explicit resolution-limit and empty-result
failure states. It is not the variable-resolution surface-cell milestone below.

1. Extend the conservative octree sampler to variable-resolution surface cells,
   shared edge vertices, transition handling,
   deterministic topology, boundary clipping, and error estimates. Preserve the
   current standalone extractor and indexed native extractor as regression
   references. Avoid pruning merely on same-sign corners without field bounds.
2. Generalize plane-patch contours to arbitrary clipped plane/box polygons and
   strengthen cylinder tracing for tangencies and singular cases.
3. Extend the implemented band/box classifiers for `abs(F)<=t` and `F<=c0`. Treat `t` as a
   dimensionless level-set band, never as physical thickness. Create capped,
   broader validated visualization solids inside finite domains.
4. Add approximate signed-distance evaluation (`F/|grad F|` as a local seed,
   followed by projection) and quantify its failure near critical points before
   exposing physical thickness.
5. Prototype a local surface atlas: seed charts from the implicit normal,
   project chart samples onto F=0, fit bounded B-spline patches, measure Hausdorff
   and normal error, generate common boundary curves/p-curves, sew, and validate
   with OCCT shape checks.
6. Use only the validated patch B-Rep for `BRepAlgoAPI_Common/Cut`; retain links
   to the authoritative implicit definition and rebuild the bridge when it
   changes. Record fitting and Boolean tolerances separately.
7. Explore an OCCT-native proposal only after the external algorithms stabilize.
   It would need new geometry/adaptor contracts, intersection dispatch, face
   representation and persistence rules, meshing hooks, classifiers, BOP
   integration, and a migration story for p-curves—not merely a class derived
   from `Geom_Surface`.

## Performance plan

For native geometry, track [construction](../benchmark/native_repeats.py)
and [GUI latency](../benchmark/native_repeats_gui.py) separately. The
[results and limits](periodic-gyroids.md#measured-creation-times) include
the whole requested solid and the checks on the actual display upload.
Measure contact checking, peak memory and frame times over additional
levels and placements as the supported input set grows.

### Earlier standalone and viewport measurements

Track equation evaluation, sampling/extraction, cache upload, recompute latency,
and viewport FPS separately for 1, 3, 5, and 10 cells. The current executable
measures the first two and estimated vector storage. The native GUI benchmark
adds redraw and parameter-update timings; actual hardware/presentation FPS and
systematic intersection-time sweeps remain open.

`benchmark/native_viewport.py` now provides native GUI measurements at six grid
cells per period, including completed Qt frame-swap throughput and
parameter-change latency. Its peak RSS includes the entire process. Software
Xvfb results must be distinguished from hardware presentation FPS; no universal
accuracy or speed claim follows from these samples.
`benchmark/native_viewport.csv` records the software-rendered baseline.
`./build/implicit_intersection_benchmark` measures local projection and sampled
ray/plane/cylinder operations; `benchmark/intersections.csv` records one run.

Baseline on the development host with six grid cells per unit cell:

| Unit cells | Grid | Evaluations | Evaluation ms | Mesh ms | Triangles | Estimated mesh bytes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6³ | 343 | 0.029 | 0.401 | 936 | 157,248 |
| 3 | 18³ | 6,859 | 0.314 | 10.335 | 25,740 | 4,324,320 |
| 5 | 30³ | 29,791 | 1.328 | 47.558 | 119,520 | 20,079,360 |
| 10 | 60³ | 226,981 | 9.982 | 389.145 | 958,620 | 161,048,160 |

These are single-run engineering baselines, not statistically rigorous results.
They exclude allocator overhead, FreeCAD/Coin upload, and viewport rendering.

The current native comparison is in `benchmark/native_sampling.csv`; run it
with the fork's `FreeCADCmd benchmark/native_sampling.py`. It measures extraction
plus Python transfer, not rendering. Conservative pruning helps the sparse
sphere but adds overhead to dense gyroids; the fixed-grid gyroid sweep is not
an equal-accuracy comparison. Full results and verification scope are recorded
in [`PROGRESS.md`](PROGRESS.md).

