# Stage 4 — using native geometry in FreeCAD

Use this fork's **FreeCAD 27.1** with its matching **OCCT 8.1 development**
libraries. The [workbench](implicit-modelling-workbench.md) creates an editable
10 mm gyroid. The same geometry now drives linked measurements, Part features
and a supported set of further Booleans. [Stage 2](stage-2-native-geometry.md)
defines the fields, carriers and intersections. [Stage 3](stage-3-native-solids.md)
defines how the result qualifies as material. The geometric target remains
**0.1 mm**. See the [verification record](stage-4-acceptance.md#stage-4-verification).

## Edit a gyroid with a live measurement

From the repository root, run

```bash
bash tools/launch_demo.sh --native-references
```

![Two instances of an editable gyroid with an orange Part extension and an edge measurement](images/stage4-references.png)

1. Double-click **Editable gyroid** in the tree. The **Edit native geometry**
   command in **Implicit Modelling** opens the same task.
2. Set **Gyroid level** to **0.24**. **Apply** shows a temporary candidate.
   You can inspect the shape and its bounds. The candidate has no selectable
   elements and the document still has the original level of 0.23.
3. Choose **OK**. Both instances change. The length of the edge on the
   rotated instance grows from about **6.201 mm to 6.220 mm**. The orange
   **Conventional cap extension** follows the new top face. The small
   disconnected portion of the gyroid belongs to its second solid.
4. Use **Undo** and **Redo**. Save as FCStd, close and reopen. Allow
   **Backend Status** to reach **Native solid validation passed**. The
   saved measurement and the extension should resolve again.

For a new model choose **Add gyroid** in an empty document. See the
[task panel example](implicit-modelling-workbench.md#preview-and-commit-an-edit)
to preview a solid before committing your changes. Select an edge,
a vertex or a conventional cap and choose **Link a native edge, vertex or
conventional cap**. The new **Native reference** is a conventional Part
feature with a live **Source**. For example, extrude a planar cap using
Part's normal direction and **Create solid**. To measure a supported element
directly, select it and use FreeCAD's **Measure** command. An extra reference
object is unnecessary for that operation.

## Drill native material

```bash
bash tools/launch_demo.sh --native-material
```

![A green gyroid clipped to a cylinder and drilled along its axis](images/stage4-drilled.png)

The [example](../examples/native_material.py) clips a 10 mm gyroid with a
3 mm radius cylinder using **Common**, then cuts the result with **Bore**.
Change **Bore → Radius** from **1 mm to 1.2 mm**. Only the dependent cut
needs a new build. Inspect **Drilled gyroid → Volume Lower** and **Volume
Upper**. The interval moves from about **124–128 mm³** to **117–121 mm³**.
At level zero, inversion about the centre exchanges the two sides. Half
of the annular cylinder gives a check of `5π(3² − r²)` mm³.

Try **1.25 mm** to see a refusal. The bore touches the gyroid tangentially
at (6.25, 5, 2.5) mm. The cut clears and reports an unresolved contact.
The upstream cylinder intersection remains usable. **Undo** or return to
1.2 mm to recover. A smaller requested tolerance cannot remove a tangency.

## Choose a Boolean

Select two **whole objects** in one document and invoke the corresponding
**Part** command. The first object is the base of a Cut. Enable **Build
Solid** on an editable gyroid or a linked trim before using it as material.
The material task defaults to a solid. A boundary alone has no such
qualification.

| Inputs | Supported command | What FreeCAD builds |
| --- | --- | --- |
| Two conventional Part solids | Common, Cut, Fuse | Ordinary Part operation |
| Primitive gyroid or sphere and a supported conventional carrier | Common in either order, Cut with the carrier first | Native trim of one side of the equation. The editable single gyroid also supplies its field recipe. |
| Qualified material and a conventional solid | Common in either order, Cut with native material first | Intersect or subtract the conventional support, then qualify the result against the placed field |
| Conventional solid minus qualified material | Cut, only when the conventional solid lies wholly inside the native carrier | Prove containment by an empty conventional difference, then use the opposite side of the equation |
| Two qualified materials | Common, Cut or Fuse when both have exactly the same placed field record and material side | Apply the operation to the carriers and reapply the shared equation |

Choose the dedicated **Implicit Modelling** Common or Cut command to use
an editable gyroid's original field with a carrier explicitly. The older
[box workflow](native-part-booleans.md#earlier-solid-path) has its own source
and solid pair. Arbitrary previous boundaries, arbitrary field graphs, different
equations, opposing sides and a general union with conventional material
are unsupported.

For a material `A = K ∩ F`, `K` is a conventional solid and `F` the chosen
side of the placed field. The [composition controller](../FreeCAD/src/Mod/Implicit/ImplicitMaterial.py)
passes independent copies of the conventional supports to the
[worker](../FreeCAD/src/Mod/Implicit/App/TrimCarrier.cpp). Only those
supports enter OCCT's ordinary Boolean algorithm. It checks bounded,
outward, valid solids with at most 256 faces each, carries forward the
support tolerance allowance and rejects reported errors and warnings.
The reduced carrier must be a single supported solid. An empty or split
conventional result is refused. A single supported carrier can still give
zero or many material regions once trimmed. Solid mode repeats the native
shell, classification and volume checks. See [accuracy policy](accuracy-policy.md).

## Selections and consumers

The document object `Implicit::NativeTrimFeaturePython` owns
`Implicit::PropertyNativeTrimGeometry`. Its **Geometry** exposes native
topology through `Data::ComplexGeoData`. It has no Part **Shape**.
Each consumer resolves a specific placed element and representation.

![The curved face on the right gyroid is highlighted in blue. Its source on the left stays unselected.](images/stage4-selection.png)

The two gyroids share geometry. Here the curved region on the linked
copy is one selected implicit face. The planar caps keep their original
colour. Click an edge or vertex for a separate selection, or choose the
whole object in the tree to select the entire instance. The **Show Edges**,
**Show Vertices** and **Show Contacts** switches control which elements
you can pick. Turning off a layer clears its highlights even if the
pointer stays still. To hide the entire feature instead, press **Space**.
Press **Space** again to show it with the same elements highlighted.
A visible link keeps its own selection while its source is hidden.

### Pick one solid or shell

In **Implicit Modelling**, click one face, edge or vertex of a validated
solid. Right-click and choose **Select Containing Shell** for its closed
surface or **Select Containing Solid** for the material. The same commands
appear in the workbench menu. A selected shell can also expand to its
solid. The selection stays on the instance you picked. Boundary-only
models and isolated contacts have no containing solid.

| Cut at level 1.42 | Common at level 1.43, clipped view of a rotated link |
| --- | --- |
| ![One selected gyroid island beside the other seven solids](images/stage4-island.png) | ![A selected inner shell in a box with eight gyroid cavities](images/stage4-cavity.png) |

Try **Build Solid** with **Iso Value** 1.42 and **Operation** Cut in the
10 mm gyroid. Each island is a separate solid. Switch to Common for a
single solid with eight cavities. Each cavity has its own inner shell.
Use a clipping plane to see the inner walls. Select one wall and choose
**Select Containing Shell** to highlight just that cavity. **Select
Containing Solid** includes the outer shell and all eight inner shells.

### Use the selected element

| Consumer | Supported input and behaviour |
| --- | --- |
| Viewport and tree | Actual faces, shared edges, vertices and optional contact markers. Chart seams have their own visibility setting. Expand a pick to its shell or solid, or use the mapped name. |
| Draft | Endpoint on vertices and edges, Midpoint on finite edges, Near on edges and supported face interiors. Intersection pairs one selected native face with a finite straight Part edge. [Snap details](draft-native-snapping.md) |
| Measure | Placed conventional vertices, edges and cap faces. Position, length, area and distance are exercised by the tests. Whole material and implicit faces offer no ordinary Part measurement. |
| Part reference | A detached conventional edge, vertex, cap or supported contact element follows its mapped source. A consuming Part feature has its own numerical contract. |
| Native queries | Whole-region classification, individual solid classification and qualified material volume intervals. Unresolved classification remains explicit. |
| Mesh | Optional detached preview with local checked coordinates, a separate placement and a native face number for each facet. It is disposable and cannot establish validity or create a solid. |
| Part shape lookup | Direct lookup of a native object or mixed aggregate returns no Part shape. This prevents a group containing ordinary parts and native material from losing the native portion silently. |

The Part Common, Cut and Fuse **GUI commands** dispatch to the native task
when appropriate. Directly constructing a conventional `Part::Cut` in
Python follows the conventional contract. Raw native operands are declined
by Compound, Section, Cut, Common, Fuse, MultiCommon, MultiFuse and Extrusion.
Use `ImplicitMaterial.create` or `ImplicitTrim.create` for native results.
Use a live reference for an operation on a conventional subelement. There
is no general guarantee for third-party tools that bypass these interfaces.

### Follow an element through edits

A visible name such as `Edge4` is the current index. The
[native name map](../FreeCAD/src/Mod/Implicit/App/TrimNaming.cpp) also
records element type, field family and side, support roles, incidence and
component information. Repeated sheets can use their location within
the field periods. A mapped reference can still identify the same edge
after it becomes `Edge5`. FreeCAD uses the mapped name in its link
properties and keeps the current readable index.

When a role is ambiguous, identity can be restricted to the exact graph.
A split, change of side or disappearing region can invalidate an old
selection. An unresolved link may display `?Edge4`. Restore the original
geometry or choose a new reference. Its old number alone cannot select a
replacement. This is a conservative policy for these builders. It cannot
track arbitrary topology changes.

### Placements

A new gyroid respects the active `App::Part`. A mixed result uses the
nearest Part shared by its inputs when available. Moving its own
**Placement** also moves the result independently. The operand and output
frames cancel shared ancestors before transformation, which preserves
exact corner coincidences.

Select a whole object link for an instance Boolean. A child path through
an assembly instance can lose its transform and is declined. Results
support same-document rigid placements, including nested Parts and chains
of `App::Link` with **Link Transform** on or off. A positive uniform
operand scale is supported where the primitive and carrier adapters
accept it. Result consumers require rigid links at every step. Nonuniform
scale, mirrors, arrays, broken links, unsupported sublinks and inadequate
coordinate precision are rejected. A pair of cancelling scales does not
make two unsupported links admissible.

## Save, restore and repair

The live field, conventional operands and feature settings define the
model. FCStd stores those inputs and the **Geometry** property's schema 2
record. The feature's `NativeTrimSchema` is a separate recipe version.
The [OCCT codec](../OCCT/src/ModelingAlgorithms/TKTopAlgo/BRepClass3d/BRepClass3d_ImplicitTrimIO.hxx)
stores `OCCT_IMPLICIT_TRIM 1` in a bounded `.nativetrim` member, or inline
for a force-XML writer. Its 160 MiB limit applies per record. The graph
contains the primitive, side, cap surfaces, shared vertices, curves,
p-curves, field selectors, contacts, oriented wires, shells and solid
relationships. Preview triangles, computed intervals, validation decisions
and runtime addresses cannot confer validity on reload.

1. Loading checks record structure and reconstructs the shared graph.
   No selectable geometry, display or validity is published from this
   pending record.
2. FreeCAD runs the native checks against the live operands. OCCT can
   adopt the stored topology if the record, decoded graph and fresh
   construction agree. History, classification, numerical bounds and
   the display come from the new check.
   [Whole-period gyroids](periodic-gyroids.md) saved with the adaptive
   builder may need a second check using that construction to preserve
   their mapped references. The stored graph must match byte for byte
   after requalification. Each check obeys the current work limits.
3. Changed operands or a different numerical representation can require
   a fresh result. Legacy recipe-only documents build from their inputs
   and gain a topology record on the next save. A legacy boundary
   without solid settings stays in boundary mode.
4. A missing, unsupported or malformed referenced record leaves the
   geometry unavailable. Keep a copy of the original file. To regenerate
   from the remaining live operands, use `ImplicitTrim.repair(obj)` in
   the Python console and inspect the resulting status before saving.

Saving while work is in progress preserves the current recipe. If validation
of a stored graph is still running, that archive remains pending on reopen.
If an edit has already withdrawn the old graph, the file can instead contain
an empty geometry record. FreeCAD rebuilds it from the edited inputs on
open. A missing file **named by** a record is a different case and requires
the explicit repair described above.

While a background recompute is pending, dependent references,
measurements and supported Part results withdraw stale outputs. The
same rule applies to cached conventional outputs during restore. They
retry after publication. A failed build also clears picks and volume
reports. Check **Backend Status**, restore a valid setting and let
recompute finish. Apply in the editor is different from changing the Data
tab directly. The editor keeps a private candidate until OK, preserves
expression-driven inputs and discards cancelled or superseded jobs.

## Python console

With the **One gyroid, two instances** example open, try

```python
import FreeCAD as App
import Implicit, ImplicitTrim
from ImplicitConsumers import select

doc = App.ActiveDocument
obj = doc.GyroidBoundary
print(Implicit.nativeTrimStatus(obj))
edge = select(doc.Cell, "Instance.Edge1")
region = select(doc.Cell, edge.containing_path("solid"))
print(region.path, region.volume_interval())
path = edge.path
shape, deviation = edge.part_copy()
print(path, shape.Length, deviation)
print(select(obj).volume_interval())
print(select(obj, "Solid1").classify((1., 1., 1.), .01))
```

`select(root, path="", container=None)` resolves one snapshot. The default
frame is the document's world frame. An optional output container requests
its local frame. `operations` lists the capabilities for that selection.
`containing_path("shell")` and `containing_path("solid")` follow the
native topology and keep the link prefix. A region's `volume_interval()`
applies to that solid alone, in mm³.
Use `select(doc.Cell, path)` again after an edit. A retained snapshot still
represents the earlier geometry. To keep a live reference in the tree use
`ImplicitReference.create(doc.Cell, path)` after importing `ImplicitReference`.

`select(obj).preview()` returns a detached mesh, its `face_numbers` array,
a length bound `deviation` and the mapped path. `snap` takes a mode and a
point. `intersect` takes two segment endpoints. Both operate on the selected
element. The [consumer API](../FreeCAD/src/Mod/Implicit/ImplicitConsumers.py)
checks the placement and refuses unsupported capabilities. A smaller
requested tolerance can reject an existing representation.

To create a native material operation programmatically, open the drilled
example and run the following in a fresh transaction context. The new
feature shares its input objects with the existing result.

```python
import FreeCAD as App
import ImplicitMaterial

doc = App.ActiveDocument
result = ImplicitMaterial.create(doc.Core, doc.Bore, "Cut")
doc.recompute()
print(result.Name, result.SolidValidated, result.SurfaceErrorBound)
```

## Rebuild and verify

Use the [matched build commands](stage-2-native-geometry.md#rebuild-and-verify)
from the root. Reconfigure OCCT after changing its source manifests.
Rebuild FreeCAD's App, Part, Measure, Mesh, Draft and Implicit modules
together. The geometry and consumer interfaces cross library boundaries.
Keep two compile jobs and one link job for FreeCAD. Stop processes using
a library before replacing it. The separate OCCT 7.9.3 compatibility build
cannot open these native documents.

To include the ordinary FreeCAD regression suites used for this milestone,
enable `BUILD_TEST` in the FreeCAD configuration. Copy the current test
modules from the same checkout and enable the two extra CTest entries.

```bash
cmake --build build-freecad-occt8 --parallel 2 --target \
  PartScripts MeasureScripts MeshScripts MeshTestData TestSources
cmake -S tests/freecad_occt8 -B build-freecad-occt8/migration-tests \
  -DIMPLICIT_MIGRATION_STANDARD_TESTS=ON
```

For a focused check after building, run

```bash
build-occt-implicit/native-face-tests/implicit_occt_native_face_tests \
  --gtest_filter='BRepClass3dImplicitTrimIO.*'
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests \
  --output-on-failure -R '^implicit_occt8_(trim_.*|gui_(trim_.*|draft_intersection)|demo_(references|material)|(gui_)?standard_consumers)$'
```

The [complete evidence](stage-4-acceptance.md#stage-4-verification) also
covers the underlying boundary and material tests. With both local
configurations built, run the full suites in sequence.

```bash
python3 tools/with_xvfb.py ctest --test-dir build --output-on-failure
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests --output-on-failure
```

On a host with a time limit per command, the current 141-test
configuration can also run in two batches. Check the count with
`ctest --test-dir build-freecad-occt8/migration-tests -N` if the
configuration has changed. CTest repeats the two runtime checks in
the second batch.

```bash
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests -I 1,105 --output-on-failure
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests -I 106,141 --output-on-failure
```

Stage 4 covers the workflows above. [Repeating gyroids](periodic-gyroids.md)
on aligned boxes now reuse a certified section. Manufacturing exchange,
generic UV-based tools on implicit faces, arbitrary field combinations
and scaling other field families require separate work.
