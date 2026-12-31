# Repeating native gyroids

[Open the illustrated PDF tutorial](gyroid-tutorial.pdf) or start with
[the editable FCStd examples](../examples/gyroids/README.md). Each example
uses the same 10 mm cube and contains a single native gyroid feature.

## Make 1,000 periods in one solid

1. Open a new document in the [matching FreeCAD and OCCT 8 build](TRY_IT.md).
   Choose **Implicit Modelling → Add editable gyroid boundary (10 mm cube)**.
2. Double-click **Gyroid boundary**. Leave **Gyroid level** at 0 and
   **Tolerance** at 0.1 mm. Enable **Build solid**.
3. For a 10 mm cube set **Period** to **1 mm**. For a 100 mm cube set
   **Length**, **Width** and **Height** to **100 mm** and leave **Period**
   at **10 mm**. Set all the dimensions in the task panel before building.
4. Click **Apply**, check **Solids 1**, then **OK**. Press **V**, then **F**
   to fit the result if you enlarged the box. Select the feature and confirm
   **Solid Validated**. Either size gives 121 faces, 354 edges and 235 vertices.

![A 100 mm gyroid viewed in FreeCAD with ten periods along each edge](images/periodic-gyroid-1000.png)

For **8,000 periods**, use the 10 mm cube with **Period** at **0.5 mm**
or a 20 mm cube with **Period** at **1 mm**. Keep level zero and the
0.1 mm tolerance. Both 20 × 20 × 20 arrays give one solid, one shell,
241 faces, 714 edges and 475 vertices. Under **Data → Trim result**,
**Surface Error Bound** should be at most 0.048957 mm and 0.097913 mm
respectively. Both use 584,808 triangles. The corners look more angular
when zoomed in than in the 1,000-period example.

All the periods belong to one continuous field. Only the outside of the
box has caps. There are no interior box walls or separate objects to fuse.
**Cut** retains the opposite material. Leave **Build solid** unchecked if
you only need the boundary. The older four-object solid command and the
standalone field preview have separate builders.

## Measured creation times

For eight periods in the original 10 mm cube, solid creation was
**93.6× faster**. A 1,000-period solid in the same box took
**784 ms**. The earlier build exhausted its cell budget at this
size. A cell limit in the table means that no result was produced.

These are medians of three fresh constructions per case on 2026-12-31.
Times include the box, field, native topology, requested material checks and
the check of actual display coordinates. Loading FreeCAD, returning
diagnostic data, drawing the viewport and saving a file are outside this
timer. Each row uses the same 0.1 mm length target before and after.
The last column rounds the combined surface error bound up in mm.

| Box edge | Period | Repeats | Result | Before | After | Triangles | Bound |
| ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 10 mm | 10 mm | 1 | Boundary | 1,201 ms | 10 ms | 3,816 | 0.059927 |
| 10 mm | 10 mm | 1 | Solid | 1,298 ms | 23 ms | 3,816 | 0.059927 |
| 10 mm | 5 mm | 8 | Solid | 3,955 ms | 42 ms | 13,344 | 0.059967 |
| 20 mm | 10 mm | 8 | Solid | 5,341 ms | 67 ms | 29,088 | 0.059928 |
| 30 mm | 10 mm | 27 | Solid | Cell limit | 180 ms | 96,552 | 0.059928 |
| 10 mm | 2 mm | 125 | Solid | Cell limit | 237 ms | 113,400 | 0.042996 |
| 10 mm | 1 mm | 1,000 | Boundary | Cell limit | 530 ms | 400,800 | 0.046392 |
| 10 mm | 1 mm | 1,000 | Solid | Cell limit | 784 ms | 400,800 | 0.046392 |
| 100 mm | 10 mm | 1,000 | Solid | Cell limit | 1,099 ms | 592,800 | 0.097862 |
| 100 mm | 10 mm | 1,000 | Cut solid | Cell limit | 1,085 ms | 592,800 | 0.097862 |
| 18 mm | 1 mm | 5,832 | Solid | Cell limit | 1,476 ms | 598,752 | 0.071171 |
| 10 mm | 0.5 mm | 8,000 | Solid | Cell limit | 1,612 ms | 584,808 | 0.048957 |
| 10 mm | 0.5 mm | 8,000 | Cut solid | Cell limit | 1,628 ms | 584,808 | 0.048957 |
| 20 mm | 1 mm | 8,000 | Solid | Cell limit | 1,659 ms | 584,808 | 0.097913 |
| 20 mm | 1 mm | 8,000 | Cut solid | Cell limit | 1,674 ms | 584,808 | 0.097913 |

At level 0.23, a 10 mm box with a 5 mm period went from 3,728 ms
to 201 ms, retaining both solids including the small corner piece.
At level 1.49 and a 2 mm period the same box gave 1,000 separate solids
in Cut (318 ms) or one solid with 1,000 cavities in Common (356 ms).
The [22-case results](../benchmark/native_repeats.csv) include both builds,
minima and maxima, topology, work counters and explicit refusals.

**Where the time went.** In [separate worker runs](../benchmark/native_repeats_phases.csv),
sampling at 5 ms intervals showed about 0.67 s in subdivision and
2.41 s in geometry construction for the original eight-period solid.
The new 1,000-period, 10 mm solid spent about 0.04 s building the
reference triangles. Its two independent contact checks took about
0.47 s together. The same checks took 0.98 s at 8,000 periods.
Assembly, validation and viewport memory still grow with output size.

### GUI latency

The [GUI measurements](../benchmark/native_repeats_gui.csv) time button
clicks through a completed Qt framebuffer swap. The Linux test ran under
Xvfb with Mesa software rendering and navigation animations enabled.
Each run creates a fresh default boundary and edits the same 10 mm cube
through periods of 5, 2, 1 and 0.5 mm. The old build stopped at 5 mm.
Numbers are three-run medians. Startup and first-use costs vary.

| Operation | Before | After |
| --- | ---: | ---: |
| Add default boundary and fit | 2,131 ms | 91 ms |
| Apply 8-period solid | 4,362 ms | 126 ms |
| OK after Apply, 8 periods | 379 ms | 24 ms |
| Apply / OK, 125 periods | Unavailable | 375 ms / 47 ms |
| Apply / OK, 1,000 periods | Unavailable | 1,077 ms / 88 ms |
| Apply / OK, 8,000 periods | Unavailable | 2,089 ms / 134 ms |

The first Add in a fresh process took 814 ms on the new build.
Whole-process peak resident memory across all three runs was
832 MiB through 8,000 periods and 876 MiB on the old eight-period run.
The two peaks cover different workloads. Hardware rendering and monitor
refresh can change the visible timings.

### Returning to a previous size

The [edit history comparison](../benchmark/native_repeats_history.csv) used
the same optimized program twice. Each run alternated ten times between
1,000 and 8,000 periods in one document. The control forced a fresh build
for every edit. Reusing an identical result still in undo history reduced
median Apply time from 1,069 ms to 209 ms at 1,000 periods and from
2,060 ms to 358 ms at 8,000 periods. These medians cover the four
return visits to each size. Both runs retained all 11 undo entries
including creation. Peak resident memory went from 1,215 MiB to
801 MiB. Different recipes still consume memory in undo history.

## Limits and failure recovery

- The fast path needs a rectangular box aligned with the field, exactly
  whole periods on all three axes and a starting coordinate on a half-period
  boundary per axis. Different repeat counts and a shared rigid placement
  work. Use dimensions like 30 mm and 10 mm for three repeats. A period of
  3.33333333 mm in 10 mm leaves a sliver. The builder never rounds it away.
- The regularized gyroid path accepts level zero, absolute levels from
  0.00001 through √0.75, and absolute levels strictly between √2 + 0.005
  and 1.495. Other levels, partial periods, holes and curved carriers use
  the existing adaptive or contact rules. Singular inputs can still fail.
  In Python, `ImplicitOCCT.inspect_trim(obj.Geometry)["periodic_gyroid"]`
  reports the construction used for this result.
- The default limits remain 4,000,000 work cells, 600,000 triangles and
  depth 18. Size, pitch and tolerance all matter. At level zero and
  0.5 mm period, increasing the 10 mm cube to **10.5 mm** gives 21³
  periods. Even the compact arrangement needs 673,016 triangles.
  At 2 mm period a 40 mm cube has only 20³ periods, but the
  compact arrangement cannot meet the same error target. The next
  finer layout exceeds the limit. In both cases **Apply** reports
  `triangle_budget`. Reduce the count or **Cancel** to keep the last
  accepted result. A failed document recompute clears stale geometry.
- The geometric target includes coordinates rounded for display. It does
  not set volume accuracy or manufacturing tolerance. **Volume interval**
  is an absolute interval width in mm³ for the whole result. Zero requests
  1% of the box volume. Check **Volume Lower** and **Volume Upper**.
- A saved adaptive graph may need the older construction once per reopen
  to retain its exact references. The field and live operands always
  determine validity. Existing numbering can change after an edit.
  [Mapped references](stage-4-freecad-integration.md#save-restore-and-repair)
  require an unambiguous identity.

## How construction works

The [dispatcher](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitTrim.cxx)
checks the exact stored lattice coordinates, six box supports and field
frame. At level zero it also requires all eight corner classifications.
Half-period translations flip the signs of two neighboring products.
Reversing the matching sine axes and exchanging their wall labels restores
the equation while preserving orientation.

- **Level zero.** [The chart builder](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitTrimGyroid.cxx)
  folds each quarter-period cube into the positive octant. The 48 mixed
  sign choices per period reduce to one chart by symmetry. Its coordinates
  use a monotone solve in x at fixed y and x + z. The four boundary arcs use
  shared knots on `atan(sin(t))`. The builder bounds displacement at matching
  chart parameters using the residual, a bound on x + z interpolation
  and recursive subtriangle checks. It checks projected winding and can
  split a saddle diagonal without introducing a vertex on a shared side.
  When even the coarsest grid exceeds the work limit, a second layout
  keeps every exterior edge fixed and moves interior vertices along the
  field. It replaces selected four-triangle fans with two triangles
  sharing a diagonal. For all 32 combinations of chart orientation,
  fixed or moved corners and diagonal choices, the builder bounds
  displacement to the final triangle at the same parameters. A removed
  center maps to the midpoint of the new diagonal. The compact layout
  targets at most 9.8% of the pitch as well as the absolute error target.
  This brings the 20³ example down from 816,000 to 584,808 triangles.
- **Other supported levels.** [The level builder](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitTrimLevel.cxx)
  proves one periodic tetrahedral grid, including every relevant combination
  of box walls. A common direction of increase for the affine and analytic
  fields bounds the movement of the zero set. A near-zero grid vertex
  triggers another spacing. Above the saddle range, the eight isolated
  regions per period are reflections of one checked quarter cube.
- **Topology and solids.** Integer keys join coincident seams across
  repeats. Only exterior caps are emitted. The usual connectivity, native
  face, wire, shell, material, contact and display checks still run.
  [Volume integration](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitBodyMaterial.cxx)
  weights the bounds for whole periods before applying the absolute
  tolerance. A tile shared by distinct owners is split by the material
  partition. Congruent islands share a volume integral only after checking
  the individual shells and their owners. Classification uses the field
  independently of the disposable display triangles.
- **Contact checks.** The [bounding box tree](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitContactTree.hxx)
  partitions disjoint ranges and checks batches of triangle pairs on the
  OCCT thread pool. It uses up to six threads including the caller and can
  run serially if the pool is busy. The caller charges the exact pair
  counts before dispatch and checks cancellation between batches. OCCT
  and FreeCAD build separate trees and run their respective tests on the
  stored double coordinates and the actual display grid. In the connectivity
  and shell checks, OCCT [indexes incident edges](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitIncidence.pxx)
  by node. Each pass that evaluates normals caches gradients by node and
  support for the duration of that pass.
- **FreeCAD.** [The GUI module](../FreeCAD/src/Mod/Implicit/Gui/AppImplicitGui.cpp)
  copies checked coordinates, analytic normals and face indices into
  Coin-owned buffers on the GUI thread. The private preview has no active
  picks. Only publishing that exact native owner promotes its scene and
  enables selection. [The editor](../FreeCAD/src/Mod/Implicit/ImplicitTrimEdit.py)
  reuses unchanged results. For an editable box gyroid it also remembers
  up to 20 recent recipes in the current view. These references are weak.
  A result is available only while undo history or another reader owns it.
  Reuse requires an exact match of the field, frozen box, operation,
  tolerance and all applicable work and solid settings. An expired
  result needs a fresh build. This lookup excludes linked features,
  uncommitted previews and archive verification.
  Automatic fitting skips animation for an empty scene and restores
  the view's previous animation setting.

## Independent geometry checks

The [repeat reference test](../tests/freecad_occt8/trim_reference.py)
solves the gyroid equation on section lines in every period. It measures
distances to the actual uploaded triangles and edge segments. In reverse
it brackets roots starting at triangle centroids and edge midpoints with
enough clearance from other walls. Each measurement must fit the
individual model's reported bound.

| Model and operation | Exact surface samples | Largest distance to triangles | Largest reverse bracket distance |
| --- | ---: | ---: | ---: |
| 1,000 periods, 10 mm cube, Common | 2,000 | 0.008980 mm | 0.002819 mm |
| 1,000 periods, 100 mm cube, Cut | 2,000 | 0.085317 mm | 0.049264 mm |
| 125 periods, level 0.23, Common | 250 | 0.031845 mm | 0.033931 mm |
| 8,000 periods, 10 mm cube, Common | 16,000 | 0.035743 mm | 0.020438 mm |
| 8,000 periods, 10 mm cube, Cut | 16,000 | 0.035743 mm | 0.020438 mm |
| 8,000 periods, 20 mm cube, Common | 16,000 | 0.071486 mm | 0.040876 mm |
| 8,000 periods, 20 mm cube, Cut | 16,000 | 0.071486 mm | 0.040876 mm |

These are sample maxima rounded up. Across the seven runs the surface
checks covered 68,250 exact roots and 3,296,336 triangle centroids.
The edge checks covered 21,900 exact roots and 100,362 segment midpoints.
The largest measured edge distance was below 0.072696 mm. The analytical
bounds in the creation table apply to the complete model.

The [stress test](../tests/freecad_occt8/repeat_stress.py) covered
36 solid builds, including 1 × 1 × 128,
3 × 2 × 128 and 24 × 16 × 20 boxes, shifts by half a period and
both signs of the level. All 11,880 classifications away from the
boundary agreed with direct evaluation of the field. Eight further
cases reached the triangle limit and returned no solid.

## Performance outside whole-period boxes

The [general builder benchmark](../benchmark/native_carriers.py) times
four cases that cannot use a repeated section. Each still goes through
the shared connectivity and contact checks. Both builds reported
identical cell and triangle counts, topology counts, volume intervals,
surface error bounds and numbers of overlapping triangle pairs.

| Solid operation | Before | After | Time saved |
| --- | ---: | ---: | ---: |
| Remove a 1 mm radius implicit sphere from a 4 mm cube | 29.5 ms | 27.1 ms | 7.9% |
| Intersect a 9 × 10 × 10 mm box with an 11 mm period gyroid at level 0.21 | 674.9 ms | 604.4 ms | 10.4% |
| Intersect the default gyroid with a cylinder of radius 3 mm | 795.9 ms | 756.4 ms | 5.0% |
| Intersect the default gyroid with a box drilled at radius 1.75 mm | 1,683.3 ms | 1,596.2 ms | 5.2% |

These are [three-run medians](../benchmark/native_carriers.csv) on the
same workstation, including construction of the conventional operand.
Percentages use the unrounded medians. The much larger gains for aligned
arrays depend on reusing the checked geometry of a period.

## Reproduce the measurements

Build [both forks together](stage-4-freecad-integration.md#rebuild-and-verify).
The reference machine used an AMD Ryzen 5 4600H, GCC 16.2.1, OCCT 8.1
development in Release mode and FreeCAD 27.1 in RelWithDebInfo mode.
The baseline used FreeCAD `14057225ac` and OCCT `bb148e22cf` before the
periodic changes. The optimized sources are FreeCAD `2c5654e3fc` and
OCCT `84c65f095c`. The GUI measurements used the BIM-free local build.
Use separate matching binaries for each revision. Run on an idle machine.

```bash
fc="$PWD/build-freecad-occt8/bin"
export IMPLICIT_RUNS=3
ctest --test-dir build-freecad-occt8/migration-tests \
    -R '^implicit_occt8_repeat_reference$' --output-on-failure
"$fc/FreeCADCmd" "$PWD/tests/freecad_occt8/repeat_stress.py"
IMPLICIT_CSV="$PWD/build-freecad-occt8/repeats.csv" \
    "$fc/FreeCADCmd" "$PWD/benchmark/native_repeats.py"
IMPLICIT_CSV="$PWD/build-freecad-occt8/carriers.csv" \
    "$fc/FreeCADCmd" "$PWD/benchmark/native_carriers.py"
IMPLICIT_PROFILE=1 IMPLICIT_CSV="$PWD/build-freecad-occt8/phases.csv" \
    "$fc/FreeCADCmd" "$PWD/benchmark/native_repeats.py"

profile=$(mktemp -d)
FREECAD_USER_HOME="$profile" LIBGL_ALWAYS_SOFTWARE=1 \
    IMPLICIT_GUI_CSV="$PWD/build-freecad-occt8/repeats-gui.csv" \
    python3 tools/with_xvfb.py dbus-run-session -- "$fc/FreeCAD" \
    --disable-addon BIM --user-cfg "$profile/user.cfg" --system-cfg "$profile/system.cfg" \
    "$PWD/benchmark/native_repeats_gui.py"
```

The manual stress test polls real workers during both Common and Cut.
It cancels 8,000-period jobs in eight places, including each of the
two contact checks. It requires the cancelled results to be unavailable
and a subsequent full build to succeed. It reports missed short phases
as failures, so run it without competing builds.

The [command-line benchmark](../benchmark/native_repeats.py) accepts
`IMPLICIT_CASES=eight-solid,thousand-solid` to select cases. With
`IMPLICIT_PROFILE=1` it samples the native job every 5 ms, once per
case. Short phases may be missed. Separate contact rows come from the
native and display checks, in that order. Set
`IMPLICIT_BASELINE=1` only with the earlier build to record expected
budget refusals. The [GUI benchmark](../benchmark/native_repeats_gui.py)
runs in a fresh FreeCAD process and closes it when done. For the history
comparison run that GUI command twice with separate profiles and CSV
paths. Set `IMPLICIT_RUNS=1` and use `IMPLICIT_REVISIT=fresh` for one run,
then `IMPLICIT_REVISIT=1` for the other. The first run clears only the
test view's weak lookup before each edit. Both keep every undo entry.
Neither benchmark asserts a speed threshold.
