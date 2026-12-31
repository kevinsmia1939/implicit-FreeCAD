# Stage 3 native solids

A **solid** is one connected region of retained material, with an outer
shell and any cavity walls. A successful build contains one OCCT
`TopoDS_Solid` per region. Its faces share the edges and vertices produced
by the [Stage 2 trim builder](stage-2-native-geometry.md). Each implicit
face still evaluates its original equation. The builder checks a temporary
surface mesh against the native topology and uses it for display. Material
queries continue to work after the kernel discards that mesh.

Use the fork's matched OCCT 8 build. The separate OCCT 7.9 installation
cannot open these features with their native behaviour.

## Try it in FreeCAD

From the repository root, launch one of these examples.

| Model | Command | Initial material |
| --- | --- | --- |
| Editable 10 mm cube | `bash tools/launch_demo.sh --native-gyroid --solid` | Half the cube, 500 mm³ |
| Gyroid inside a cylinder | `bash tools/launch_demo.sh --native-trim --solid` | Half a cylinder of radius 3 mm and height 10 mm, 45π mm³ |
| Gyroid in a plate | `bash tools/launch_demo.sh --native-plate --solid` | Two conventional Part cuts with editable bores, followed by Common |

In **Implicit Modelling**, **Add gyroid** makes a single editable boundary.
Set **Data → Native solid → Build Solid** to true on that object. The
existing trim task also has **Build solid** for a new Common or Cut.
Boundary mode remains the default. Older files open in their original mode.
The older four-object **Add native gyroid solid** command uses its own
[restricted builder](native-solids.md).

Wait for **Backend Status** to report **Native solid validation passed**.
Check **Solid Validated**, **Solid Count**, **Shell Count**, **Volume Lower**
and **Volume Upper** under **Solid result**. **Surface Error Bound** under
**Trim result** includes the display upload. A hidden feature can have a
valid solid with no graphics. Show the feature to restore the picks.

### Eight islands or eight cavities

Keep the 10 mm cube and 10 mm period. Set **Iso Value** to 1.42 and
**Volume Tolerance** to 0.5 mm³. Changing **Operation** swaps the material
side while keeping the gyroid equation fixed.

| Operation | Solids | Shells | Faces | Volume interval in mm³, rounded out |
| --- | ---: | ---: | ---: | ---: |
| Cut | 8 | 8 | 8 | 14.407 to 14.907 |
| Common | 1 | 9 | 14 | 985.093 to 985.593 |

![All eight detached gyroid solids visible and selectable after reopening the Cut model](images/stage3-islands.png)

The eight connected sheets in Cut are each closed without a seam, so
there are no edges or vertices to pick. A single smooth sheet may bound
a complete island. In Common the box hides those sheets inside the solid.
Each is a cavity wall. A face, edge or vertex number belongs to the current
build. Inspect the result again after editing.

To test a contact-only case, change **Iso Value** to 1.5 in Cut. The eight
maxima are isolated points. **Show Contacts** displays them. Solid count and
volume are zero. At level 1 the default box instead has a nontransverse
contact that prevents qualification. The feature reports a failure and
clears the previous geometry and bounds. Reset the level to zero to recover.

### Two periods along each axis

For a larger test, use a 10 mm cube, **Period** 5 mm, **Iso Value** 1.49
and **Volume Tolerance** 0.1 mm³. The geometric target stays at 0.1 mm.
Each of the eight unit cells contains eight islands in Cut. The
[level sweep](../tests/freecad_occt8/trim_sweep.py) checks every individual
solid against the 128 positive and negative extrema of the gyroid. It also
checks each island's volume interval against one sixty-fourth of the
independently integrated material volume.

| Operation | Solids | Shells | Volume interval in mm³, rounded out | Surface bound in mm, rounded up |
| --- | ---: | ---: | ---: | ---: |
| Cut | 64 | 64 | 0.5118 to 0.6116 | 0.088851 |
| Common | 1 | 65 | 999.3884 to 999.4882 | 0.088851 |

At this period, changing the Cut level to 1.42 also gives 64 solids.
With the same 0.1 mm³ volume tolerance the new periodic builder used
237,824 display triangles and enclosed 14.5511 to 14.6510 mm³.
See [repeating gyroids](periodic-gyroids.md) for a 1,000-island case
and an example that exceeds the default triangle limit.

## Scope and outputs

The [supported fields and carriers](stage-2-native-geometry.md#what-the-boundary-represents)
and [contact rules](stage-2-native-geometry.md#tangencies-and-singularities)
carry over from Stage 2. Common retains the material inside the carrier
where F ≤ 0. Cut requires the carrier first and retains F ≥ 0. Both use
regularized material. There is no automatic wall thickness. Reversing the
sign of an editable gyroid also reverses its meaning as a field operand.

| Outcome | `material_validated` | `solid_validated` | Native result |
| --- | --- | --- | --- |
| Boundary mode | False | False | Boundary only |
| Qualified material | True | True | One or more solids in a compound |
| Proven empty or pure contact | True | False | Empty compound, optional contact metadata, zero volume |
| Invalid, unresolved, cancelled or over budget | No published owner | No published owner | Diagnostic and no partial geometry |

The [OCCT body API](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBody.hxx)
has a construction guarantee. Treat returned TShapes as read-only.
Native validity here covers the field-aware operations below. Generic
UV-based OCCT algorithms, `Part::Feature::Shape`, arbitrary Booleans of
previous results, general mixed Fuse, mass properties, fillets and exchange
remain outside that guarantee. In particular, do not pass an implicit face
to an ordinary B-Rep classifier, mesher or STEP writer.

Stage 3 documents retained the recipe and rebuilt on reopen.
[Stage 4 persistence](stage-4-freecad-integration.md#save-restore-and-repair)
adds a versioned record to the `Geometry` property and migrates older
documents. Reopening requalifies the live result even when the stored
topology can be reused. Generated surface meshes, validation flags and
volume intervals are transient. Part operands use their own persistence
and may have a different binary representation after reload. The
[material operations](stage-4-freecad-integration.md#choose-a-boolean)
use qualified native operands within a restricted set of carrier and
equation combinations.

## Query a solid

In the matched FreeCAD Python console, create a private owner and check
the two sides of the gyroid.

```python
import ImplicitOCCT as native
import Part

field = native.gyroid(10., 0., (0., 0., 0.), (10., 10., 10.))
box = Part.makeBox(10., 10., 10.)
owner = native.native_body(box, field, "common", volume_tolerance=1.)
report = native.inspect_trim(owner)
assert report["solid_validated"] and report["solid_count"] == 1
assert report["volume_lower"] <= 500. <= report["volume_upper"]
assert report["volume_upper"] - report["volume_lower"] <= 1.
assert native.query_trim_solid(owner, (8.75,)*3, .001, solid=1)["state"] == "inside"
assert native.query_trim_solid(owner, (1.25,)*3, .001, solid=1)["state"] == "outside"
q = native.query_trim_solid(owner, (5.,)*3, .001)
assert q["state"] == "boundary" and q["region"] == 1
print(report["solids"][0], q["inside"], q["outside"])
```

For a document example, run this script in `build-freecad-occt8/bin/FreeCADCmd`.
In the GUI the one-object feature builds asynchronously. Wait for the
status before reading the result.

```python
import FreeCAD as App
import Implicit
import ImplicitOCCT as native
import ImplicitTrim

doc = App.newDocument("TwoBodies")
obj = ImplicitTrim.create_gyroid(doc, build_solid=True)
obj.IsoValue = .21
doc.recompute()
assert obj.SolidValidated and obj.SolidCount == 2
point = (.01, .01, .01)
corner = native.query_trim_solid(obj.Geometry, point, .001)["region"]
assert corner in (1, 2)
for i in (1, 2):
    solid = obj.getSubObject(f"Solid{i}")
    hit = Implicit.classifyNative(solid, point, .001)
    assert hit["solid_validated"] and hit["selected_solid"] == i
    assert hit["region"] == (corner if i == corner else 0)
    print(i, solid.BoundBox, hit["state"])
```

For a linked feature use `ImplicitTrim.create(field, carrier, "Common", build_solid=True)`
with document objects. For either factory `volume_tolerance` is optional.
`native.native_trim` and `native.start_trim_job` accept `build_solid=True`.
The latter returns a worker job. Check `native.native_job_status` and
consume the successful result once with `native.take_trim_job`.

- `native.inspect_trim` returns `solids`, `shells`, per-face `components`
  and `regions`, bounds and work counts. The first entry in each solid's
  `shells` list is its exterior. Shell records list the incident faces,
  parent shell, cavity flag, Euler characteristic and triangle count.
- Python numbers solids and shells from one. `solid=0` queries their
  union. In C++ indices start at zero and `-1` means the union. A definite
  `inside` or `outside` answer carries a lower clearance bound. A
  `boundary` answer requires strict witnesses on both sides within the
  requested distance and a bracket at most 1/256 of that distance.
  `region` identifies the interior or its witness. Zero indicates no
  assignment in Python. `unresolved` corresponds to `TopAbs_UNKNOWN`.
- `obj.Geometry` and `Implicit.nativeGeometry(obj)` are local to the
  feature. `obj.getSubObject("Solid1")` applies the feature placement.
  `Implicit.classifyNative` can query a whole mixed result or a selected
  solid. It requires a positive tolerance. `selected_solid` gives the
  requested number or zero for the union. `region` gives the solid that
  contains the point or the interior witness, or zero if none was assigned.
  `material_validated` and `solid_validated` describe the owning build.
  A shell alone lacks a material side for this query.
- On a placed feature, `near_boundary` corresponds to `boundary` in the
  local API. The returned `witness_first` and `witness_last` are inside and
  outside in world coordinates. FreeCAD checks the rounded points again
  after applying the placement. If it cannot keep them distinct with
  proven signs within the distance and bracket limits, it returns
  `unresolved`. Inspect `placement_resolved` and `placement_error_bound`
  for large translations.
- A selected solid's `getFaces(.1)` includes its cavities. It uses the
  checked tessellation from the build. Change **Geometric Tolerance** to
  refine it.
- A strict point inside another region is outside the selected solid.
  When the query ball can meet two regions, each needs its own witness
  pair to claim `boundary`. The solver searches smaller balls within the
  original distance limit. It needs a separate exclusion proof to report
  `outside`. An inconclusive search returns `unresolved`. Classification
  remains available after discarding the OCCT display.

### Close sheets

A full step along the field normal can jump across a narrow gap and into
the next solid. Near a possible root the classifier first tries a short
step to either side, leaving enough clearance to query both witnesses
again at zero tolerance. Near a stationary point it can also try several
directions and radii. All proposals must pass the same sign checks after
conversion to world coordinates. No sample alone can rule out a boundary.

For the 10 mm cube, consider the line through (6.25, 5, 7.5) parallel to
(0, 1, −1). At level 1.41422, Cut has two facing sheets about 0.021105 mm
apart along this line. Their gap is smaller than the 0.1 mm geometric
target. At either root, a 0.001 mm query finds the adjacent solid and
excludes the other one. At 0.1 mm the two selected-solid queries each
return their own verified pair. A corresponding test at level −1.4143
uses Common, reflected coordinates and a gap of about 0.077343 mm.

The [level sweep](../tests/freecad_occt8/trim_sweep.py) identifies each of
the eight islands by the exact gyroid extremum in its octant. At levels
1.41422, −1.41422 and 1.4143 it checks 24 roots and 18 stationary points
per model. Six points are on internal half-period planes, with two nearby
sheets. The other twelve are on the box walls, with only one sheet inside
the box. For every point it queries the union and each individual island
at 0.001 and 0.1 mm. Each boundary result must identify an adjacent
island, meet the bracket limits and pass independent gyroid sign checks.

## How the kernel qualifies material

1. **Start from the operands.** The
   [body builder](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBody.cxx)
   runs the native trim builder privately. It retains the normalized
   inequalities, frame, motion estimates and classifier of this construction.
   There is no entry point that promotes a serialized flag or a caller-edited
   triangle set into a solid.
2. **Check the surface against the native graph.** The
   [shell audit](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBodyShells.cxx)
   requires two opposite uses of each triangle segment, one cyclic fan per
   node and a connected patch per face. It checks orientation against the
   analytic gradient on all three corners. Every segment between faces
   must occur exactly once in the matching native chain. Its coordinates
   must match the placed 3D spline poles. Both faces use that same OCCT
   edge in opposite directions. The audit checks the vertex identities,
   parameters, wire closure, edge-end cycles at native vertices and
   connectivity of the face graph. Gluing patch Euler characteristics
   along the native edges and vertices must reproduce each shell's Euler
   characteristic. An entire closed field face can have no wires.
3. **Check the stored curves.** The conventional parameter curves and
   their 3D curves have matching knots, ranges and degree-one spans. On
   each span an endpoint gap plus a second-derivative bound for the
   surface image and arithmetic reserve must fit the edge tolerance and
   the reported curve budget. The surface curvature contribution is at
   most max |d²S/dt²| / 8 for a span normalized to [0, 1]. Each stored
   tolerance also has to fit the requested geometric target.
4. **Check embedding and enclosure.** The
   [contact predicates](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBodyContact.pxx)
   require strict separation beyond any shared indexed edge or vertex.
   The [enclosure check](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBodyEnclosures.cxx)
   recomputes nesting with signed axis-ray crossings independently of the
   original component labels. It accounts for uncertainty at the starting
   face and retries ambiguous hits. Orientation must alternate at each
   nesting depth. A cavity belongs to its immediate exterior. An island
   within that cavity starts a different solid.
5. **Separate the owners.** A spatial partition in the construction frame
   records at most one possible material region per leaf. The solver uses
   the boundary's motion bound, local refinement for close sheets, signed
   crossings away from moving interfaces and analytic exclusions. These
   cells can also contain air. The frozen equations decide whether a point
   is material. An ambiguous partition fails the build.
6. **Check both sides and volume.** The
   [material check](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBodyMaterial.cxx)
   requires a two-sided witness per face. A projected point must belong
   to the actual field component or lie inside the conventional trimmed
   chart. The bracket must cross that support monotonically, keep all
   other active inequalities strict and enter the predicted region. Each
   solid must have a strict interior witness, positive clearance and a
   positive volume lower bound.
7. **Publish only after assembly.** OCCT builds each solid with its
   exterior first and verifies every shell and solid in the completed
   compound. FreeCAD also checks orientation, separation and the geometric
   budget of the [actual display coordinates](../FreeCAD/src/Mod/Implicit/App/TrimDisplay.cpp).
   The [document feature](../FreeCAD/src/Mod/Implicit/ImplicitTrim.py)
   checks that the worker's request still matches the live operands.
   Cancellation, failed checks and superseded requests cannot supply new
   geometry for that feature.

## Geometric and volume tolerances

**Geometric Tolerance** is a length up to **0.1 mm**. The
[Stage 2 error budget](stage-2-native-geometry.md#the-01-mm-budget)
applies to the field, curved supports, native seams and the checked display.
It depends on conservative derivative and evaluation-error bounds for the
input field and the supported carrier checks. The solid audit adds tests
for consistency of the native graph, stored geometry, embedding, orientation,
material sides and ownership. Counts of triangles, an Euler characteristic
or a signed sum of tetrahedra alone cannot establish those properties.

**Volume Tolerance** is the maximum absolute width of the **total**
material volume interval in mm³. Its default of zero chooses 1% of the
padded, axis-aligned carrier box in the construction frame. For small
islands this can be a large fraction of the material volume. Set a smaller
positive width if needed. This is separate from the length target.

For each box the solver bounds every active inequality by two parallel
planes using the gradient, a Hessian remainder and arithmetic reserves.
It integrates each plane cut over the box. For the intersection, the
minimum of the upper volumes is an upper bound. Subtracting the sum of
the possible excluded volumes from the box volume gives a lower bound,
clamped at zero. This also works for correlated cuts. The solver refines
the most uncertain boxes first. The global sum includes boxes excluded
by the region partition. A positive analytic lower bound in an unassigned
box rejects the result. A strict interior ball supplies a positive lower
bound even for a component smaller than the requested absolute width.
Per-region bounds can sum to a tighter interval than the global one.

On [exact periodic boxes](periodic-gyroids.md#how-construction-works),
whole periods with a single material owner share a weighted integral.
Both interval endpoints and the refinement priority reflect the number
of copies. Boxes with mixed ownership retain the region partition.
For separate congruent islands the builder verifies each shell before
sharing the integral. The requested width still applies to the whole model.

| Control | Default | Maximum | Typical refusal |
| --- | ---: | ---: | --- |
| Maximum Solid Tests | 80,000,000 | 400,000,000 | `body_contact_budget` |
| Maximum Volume Cells | 1,000,000 | 4,000,000 | `body_volume_budget` |
| Maximum Cover Cells | 2,000,000 | 2,000,000 | `body_region_budget` or component separation failure |

The first two controls correspond to `maximum_contact_tests` and
`maximum_volume_cells` in the low-level Python API. The separate display
audit has its own work limit. A tighter length target requires more
surface refinement. A tighter volume target requires more integration.
When the applicable budget is exhausted the feature reports the failure.
A larger budget cannot make a singular or non-manifold input valid.

## Reference measurements

The [independent volume test](../tests/freecad_occt8/body_reference.py)
integrates the exact retained length along z for each x,y. In one column
the varying part of the gyroid is a shifted cosine. The script integrates
the resulting intervals with midpoint grids of 144² and 432² columns
per rectangle or circular sector. It subtracts through-bores using their
own circular sections. For the eleven gyroid models the two estimates of Common
differed by at most 0.006941 mm³. All 22 reference estimates fell within
their respective native intervals. The grids provide a numerical check.
The kernel derives its bounds independently from the inequalities.

| Model | Operation | Solids | Reference in mm³ | Native volume in mm³, rounded out | Surface bound in mm, rounded up |
| --- | --- | ---: | ---: | ---: | ---: |
| 10 mm cube | Common | 1 | 500.000 | 495.011 to 504.990 | 0.059927 |
| 9 × 10 × 10 mm, period 11 mm, level 0.21 | Common | 2 | 518.873 | 514.221 to 523.203 | 0.058999 |
| Cylinder, radius 3 mm | Common | 1 | 141.372 | 139.648 to 143.241 | 0.066530 |
| Two bores of radius 1 mm | Common | 1 | 227.526 | 225.028 to 229.499 | 0.069225 |
| Bore at x = 7 mm changed to radius 0.85 mm | Cut | 1 | 181.767 | 179.467 to 183.938 | 0.071753 |
| Full sphere, radius 3.2 mm | Common | 1 | 75.661 | 74.598 to 77.211 | 0.073171 |
| Quarter cylinder | Common | 2 | 12.595 | 12.280 to 12.972 | 0.066775 |
| Frustum | Cut | 2 | 62.820 | 61.645 to 64.417 | 0.071509 |

The script also checks both material signs at 3,900 interior stock points,
1,515 points in bores and 4,389 analytic field roots. Tightening the
default gyroid interval width to 1 mm³ returned 499.501 to 500.499 mm³
rounded out. The same geometry used 262,057 volume cells instead of
27,977. The displayed coordinates, seams and normals were identical.

For the edited box, the gyroid increases along each coordinate within
the first 0.5 mm cube. The three outer walls of that cube lie entirely
on the removed side. Integrating just this corner gives 0.008394 mm³
rounded to six decimal places, within its own native interval of 0.005920
to 0.011283 mm³ rounded out. The remaining piece accounts for about
518.865 mm³. Its interval was checked separately.

The [level sweep](../tests/freecad_occt8/trim_sweep.py) tests five more
corner pieces against inscribed and circumscribed tetrahedra. It also
checks seven eight-island models. Above the saddle magnitude √2, the
half-period planes separate eight equal-volume pieces. The gyroid's
symmetries map each octant to the others. Each of the 56 individual
volume intervals must contain one eighth of its model's independent
estimate. Complementary operations must produce eight cavity walls.

The separate [surface checks](../tests/freecad_occt8/trim_reference.py)
measure distances in both directions and test changes of placement, chart
seam and requested tolerance.

### A circular seam and an exact volume

The same [volume test](../tests/freecad_occt8/body_reference.py) intersects
an ordinary Part sphere with an implicit sphere. Six pairs cover equal
and unequal radii, oblique axes, a small exterior overlap and a nearly
enclosed sphere. Each pair runs in Common and Cut at two length targets.
The test calculates the common volume as the sum of two spherical caps.
Cut must enclose the stock volume less that sum. All 24 whole-material
and individual-solid intervals contained their exact reference values.

At 72 points on each exact circle the test checks a field-aware boundary
query, both witness signs and the distance to the native and displayed
seams. It checks the reverse distance at the start and midpoint of each
span. It also compares every native spline pole directly with the
corresponding uploaded coordinate. The maxima below are rounded up to
six decimal places. The sampled distances are separate from the
whole-surface bounds.

| Target in mm | Physical spans | Circle to native in mm | Native to circle in mm | Circle to display in mm | Display to circle in mm | Surface bound in mm |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.1 | 3,022 | 0.013265 | 0.013187 | 0.013265 | 0.013187 | 0.072920 |
| 0.05 | 4,019 | 0.008999 | 0.009415 | 0.008999 | 0.009415 | 0.036446 |

## Rebuild and verify

Use the [matched build commands](stage-2-native-geometry.md#rebuild-and-verify).
Reconfigure OCCT after changing a source manifest and rebuild the FreeCAD
native module and Python bindings together. From the repository root, run
the focused checks as follows.

```bash
build-occt-implicit/native-face-tests/implicit_occt_native_face_tests \
  --gtest_filter='BRepClass3dImplicitBody.*'
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests \
  --output-on-failure -R '^implicit_occt8_((gui_)?native_body(_reference|_integrals|_sweep)?|demo_solid_(gyroid|trim|plate))$'
```

The [Stage 3 verification record](stage-4-acceptance.md#stage-3-verification)
maps each gate to its tests. The complete suites include the earlier native
owners and the separate compatibility build. The focused run needs the
OCCT 8 build and a private X display for the GUI cases.
