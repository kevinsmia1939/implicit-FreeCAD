# Geometric accuracy target

The user selected **0.1 mm geometric tolerance** for the intended manufacturing
workflow and explicitly requested OCCT-native implicit faces. A minimum feature
size has not been specified. This target does not imply that current prototypes
already satisfy a whole-model accuracy or manufacturing acceptance certificate.

## Stage 2 mixed boundaries

The [Stage 2 error budget](stage-2-native-geometry.md#the-01-mm-budget)
applies to successful `BRepClass3d_ImplicitTrim` builds and the matching
FreeCAD `ImplicitOCCT.native_trim` path. FreeCAD rejects a target above
0.1 mm. Its reported **Surface Error Bound** includes displacement from
the field and support equations to the reference, deviation of curved
parameter charts, a coverage check and a reserve for rounding to uploaded
coordinates. **Curve Error Bound** covers the corresponding shared curves.
Bounds are cleared on failure. Isolated points and tangent circles have
their own native contact geometry outside the displayed face complex.

The selected tolerance is distinct from the numerical tolerances stored
on individual OCCT edges for agreement between their 3D and UV curves.
Check the result's geometric bounds when comparing an edge to the original
field. Arbitrary fields, repaired imported B-Reps, downstream tessellators
and stock Part operations do not inherit this calculation.

## Stage 3 material solids

The [native solid checks](stage-3-native-solids.md#how-the-kernel-qualifies-material)
retain the length budget above. Geometric validation checks the actual
stored 3D and parameter curves, native edge and vertex uses, surface
orientation, non-indexed contact, shell enclosure and strict material
witnesses. The guarantees apply to the supported functions with conservative
evaluation and derivative bounds. FreeCAD also checks the uploaded positions
before publishing the feature.

Material volume has its own **absolute interval width in mm³**. A setting
of zero requests 1% of the padded carrier bounding box volume. Set a
positive value for tighter control when the retained material occupies a
small fraction of the box. [Direct integration](stage-3-native-solids.md#geometric-and-volume-tolerances)
bounds the active equations over cells. The default 10 mm gyroid also
passed a width of 1 mm³ with unchanged display buffers. Failing a budget
or a qualification test prevents solid publication. No manufacturing or
generic downstream operation inherits a guarantee from the display.

## Stage 4 representation and placement

[Composed material](stage-4-freecad-integration.md#choose-a-boolean)
inherits the support allowances of earlier compositions. On each further
conventional Boolean the worker also reserves the largest stored face,
edge or vertex tolerance of each input and the resulting carrier where
applicable. It adds that allowance to the native surface, curve and
transport bounds, checks the requested limit and checks the actual
display conversion. These allowances assume OCCT's reported conventional
tolerances. They cannot certify an arbitrary imported model.

A rigid placement can still lose length resolution at large translations.
The consumer checks the native and display bounds plus a coordinate
rounding reserve. A detached Part copy or preview has its own check in
the requested output frame. The linked reference exposes **Error Bound**
in mm. A conventional extrusion or measurement derived from it follows
the consuming tool's own calculation. A volume interval in mm³ describes
the qualified native equations on their carrier. It cannot certify a
downstream extrusion, mesh or exported file.

Reopening checks the native construction again. FCStd records contain no
reusable accuracy certificate. The [verification record](stage-4-acceptance.md#stage-4-verification)
separates the point comparisons from the reported geometric bounds.

## Earlier query and meshing contracts

- FreeCAD internal length coordinates are treated as millimetres for this
  project. OCCT itself is unit-agnostic; the native-face conformance fixtures
  use the same millimetre convention and a face tolerance of `0.1`.
- Native face tolerance and ray-bracket width are geometric/model-length
  quantities. Tested isolated sign brackets refined to width <=0.1 mm put the
  midpoint within <=0.05 mm of some root in the bracket, subject to continuity
  and ordinary floating-point arithmetic. This does not prove root completeness,
  topology or whole-surface Hausdorff error.
- Sphere signed-distance values have length units. Raw gyroid values and
  level-set widths are dimensionless. **Do not substitute 0.1 for a gyroid field
  tolerance or call a level-set band a 0.1 mm wall.**
- `Implicit::Feature.Tolerance` remains a field classification tolerance;
  existing projection/controlled-extraction/patch field tolerances keep their
  documented meanings. They have not been silently changed to 0.1.
- Fitted-face field/normal sample checks and field-wide Lipschitz bounds do not
  establish a 0.1 mm geometric approximation. A manufacturing bridge must measure
  or conservatively bound geometric error separately, validate boundaries,
  topology and solids, and explicitly reject unmet targets.
- The restricted native sphere/plane-patch mesher now reports a geometric
  parameter-interpolation bound in model-length units and reserves a numerical
  coordinate margin. It is tested at 0.1 mm. This analytic sphere-only bound is
  not a gyroid bound, interval-arithmetic floating-point proof, result-mesh
  welding guarantee or whole-solid manufacturing certificate. See
  [sphere operations](native-sphere-operations.md).

The first native OCCT-face layer stores and evaluates the mathematical field
directly; it is not a mesh or B-spline approximation. The new ray tests exercise
the 0.1 mm bracket policy. Generic BOP, general trimming, topology persistence and exchange support
remain separate milestones, not implied by native geometry storage.

Native gyroid-plane sections now have a geometric cell-diagonal bound on
derivative-bound **resolved** rectangle sections, with independent analytic
reference checks. Unresolved results do not claim whole-section coverage.
Shared split seam edges are approximate, while field/plane predicates remain
authoritative. No trim-conforming gyroid surface mesh or solid certificate
follows; see [native section contracts](native-gyroid-sections.md).
