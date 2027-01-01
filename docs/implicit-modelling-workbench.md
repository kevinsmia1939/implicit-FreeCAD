# Implicit Modelling workbench

New to the workbench? [Create your first gyroid](first-gyroid.md) in six steps
or use the [illustrated PDF](gyroid-tutorial.pdf) to build up to 8,000 units
and [extrude a flat cap](first-gyroid.md#extrude-a-flat-face-with-part).

[Run the AppImage](TRY_IT.md#run-the-linux-appimage) or launch
`build-freecad-occt8/bin/FreeCAD` and choose **Implicit Modelling**.
If you are updating an older development build, [rebuild both forks](stage-4-freecad-integration.md#rebuild-and-verify)
first. A stock FreeCAD installation lacks the required geometry types.

| One editable gyroid boundary | Common with a conventional cylinder |
| --- | --- |
| ![10 mm gyroid, with visible edges and vertices](images/stage2-gyroid.png) | ![The gyroid within a cylinder of radius 3 mm](images/stage2-cylinder.png) |

## Add an editable gyroid

Click the turquoise **Add gyroid** button. Its first menu item is **Add editable
gyroid boundary (10 mm cube)**. A single **Gyroid boundary** appears in the
tree. Its native type is `Implicit::NativeTrimFeaturePython`. Construction
runs in the background. **Backend Status** shows the current phase or failure.
The first result in an empty document is fitted to the view.

| Property | Default | Effect |
| --- | --- | --- |
| Length, Width, Height | 10 mm each | Local rectangular domain from the origin |
| Period | 10 mm | Unit cell size along each axis |
| Iso Value | 0 | Dimensionless level in the gyroid equation |
| Operation | Common | Choose Cut to keep the opposite side |
| Geometric Tolerance | 0.1 mm | Upper limit on the combined model and display approximation |
| Build Solid | Off | Validate and assemble one solid per material region |
| Volume Tolerance | 0 mm³ | Maximum volume interval width. Zero chooses 1% of the carrier box volume |
| Placement | Identity | Translate or rotate the feature |

Hover over a smooth face, dark edge or vertex. Click to keep the highlighted
element selected. At an endpoint, the vertex takes priority over an incident
edge. To select the edge, move a little way along it. On a linked copy,
the highlight stays on the instance you picked.
The default model has 13 faces, 30 shared edges and 19 topological vertices.
Two isolated corner contacts are reported separately. Display triangles never
become tree objects. In the View tab change surface or edge color, toggle
edges and vertices, or show the normally hidden chart seams of curved supports.
The result counters include those seams. These appearance changes reuse the
surface buffers. Hiding a layer removes its picks and highlights.
Hiding the whole object with **Space** keeps the selection. Show the
object again to see the same highlighted elements.

With Draft available, enable **Near** to project a cursor hit to a local point
on the selected surface. Use **Endpoint** on a native vertex or **Midpoint**
on an edge to snap halfway along its stored curve. At a shared edge, move
slightly into the face to get a surface snap. A point outside the selected
trim can give no candidate.

Turn on **Show Contacts** to inspect isolated points and circles in orange.
Select a marker as `ContactVertex1` or `ContactEdge1`. A contact that already
has a visible boundary vertex keeps its usual `Vertex` pick. Contacts have
their own counts. Even an empty material region can have a selectable
contact. Try **Iso Value** 1.5 with **Operation** set to **Cut** in the
default cube to see just the isolated maxima.

Try **Period** at 5 mm for two repeats per axis. At **Period** 10 mm try
**Iso Value** 0.2 or 1.4. The value 1 makes a nontransverse contact on this
box. The feature reports failure and clears its previous result. Return to
zero to recover. Saving stores the recipe and a versioned topology record.
Reopening verifies the graph against the live operands and regenerates
the display. **Build Solid** also repeats the material checks. Change
**Operation** to switch sides of the surface. This creates no additional
wall thickness.

Hover over a property in the Data tab to see what it controls. If the
boundary disappears after an edit, check **Backend Status** first.

| Diagnostic | What to check |
| --- | --- |
| `depth_limit_or_nontransverse_contact` | Check **Maximum Depth**. At the default 18 the limit is already at its maximum. A tangent contact or singularity may require changing the level or placement. |
| `cell_budget` or `triangle_budget` | Check **Maximum Cells** or **Maximum Triangles**. At the default limits, try fewer repeats or a smaller domain. A tighter tolerance generally needs more work. |
| `component_separation` | Two nearby patches could not be separated reliably. Check the field level and the distance between the patches. |

An empty result with **Analytic contact only** is a successful computation.
Enable **Show Contacts** to inspect it. A failed computation has no current
geometry and the error measurements reset to zero.

## Repeat a gyroid

Use the dimensions and **Period** of one editable feature. For 1,000
periods, double-click the default **Gyroid boundary**, set **Period** to
**1 mm** and leave **Gyroid level** at zero. Enable **Build solid**,
click **Apply** and check **Solids 1**. Choose **OK**. You can still
select the external edges and vertices. There are no internal box walls.

For a larger box with the same repeat count, use 100 mm on all three
axes and **Period** 10 mm. For **8,000 periods** use a 10 mm cube with
a 0.5 mm period or a 20 mm cube with a 1 mm period. Keep the 0.1 mm
tolerance and level zero. Use exact multiples of the period on each axis. The
[repeat guide](periodic-gyroids.md) lists measured times, supported
levels and current limits.

## Preview and commit an edit

Double-click an editable gyroid, linked trim or composed material, or
select it and choose **Edit native geometry**. Use **Apply** to check
the proposed shape without changing the document. Use **Cancel** to
discard it or **OK** to publish one undoable edit. A failed preview
keeps the original available. The editor locks parameters controlled by
expressions. Edit the source when several features share one gyroid.

![The native task panel shows a level 0.23 gyroid with two solids and a volume interval](images/stage4-editor.png)

To reproduce this preview, create the default boundary, set **Gyroid level**
to **0.23**, enable **Build solid** and click **Apply**. The second solid is
the small disconnected piece near the lower left. The preview reports the
surface error in mm and bounds on the **combined** volume in mm³. If the
task panel overlaps the model, drag its left border or pan the view.

For a conventional feature driven by this model, select a native edge,
vertex or conventional cap. Choose **Link a native edge, vertex or
conventional cap**. Use the resulting **Native reference** as a Part
input. **Measure** works directly on supported subelements, including
ones on a placed link. Draft's **Intersection** pairs a bounded native
face with a finite straight Part edge. See the [walkthrough with two
instances and a Part extrusion](stage-4-freecad-integration.md#edit-a-gyroid-with-a-live-measurement).

## Build material solids

Set **Build Solid** to true on the one-object gyroid or a linked native
trim. This uses the same feature and input recipe. In **Solid result**,
check **Solid Validated**, **Solid Count**, **Shell Count**, **Volume Lower**
and **Volume Upper**. The first gyroid has one solid, one shell and a
volume of 500 mm³ within the displayed bounds. **Backend Status** explains
any refusal. An unsuccessful edit clears the former result.

For a quick test run `bash tools/launch_demo.sh --native-gyroid --solid`.
At **Iso Value** 1.42 and **Operation** Cut, the gyroid separates into
eight solids. Click one island and right-click to choose **Select Containing
Solid**. To select a closed surface, use **Select Containing Shell**.
Both commands keep the [picked instance](stage-4-freecad-integration.md#pick-one-solid-or-shell).
Switch to Common for a box with eight internal cavities.
See [native solids](stage-3-native-solids.md) for a picture, Python queries
and accuracy controls. Empty material and isolated tangencies produce no
solid. To inspect the contact markers, turn on **Show Contacts**.

With **Build Solid** enabled, Part **Common** can clip the result to
a conventional solid. Part **Cut** can remove a second solid from that
material. Two native solids with the same placed equation and side
can also use **Fuse** when the reduced carrier is supported. See the
[Boolean table](stage-4-freecad-integration.md#choose-a-boolean) and
[drilling example](stage-4-freecad-integration.md#drill-native-material).

## Trim a cylinder

Run `bash tools/launch_demo.sh --native-trim` from the repository root to
open the completed example. To make the same model from scratch, follow these steps.

1. Start with the default 10 mm gyroid. In the Part workbench add a cylinder
   with radius 3 mm, height 10 mm and placement translation (5, 5, 0) mm.
   This centers it in the gyroid box.
2. Select both **whole objects** in the tree. Choose **Part → Boolean → Common**
   or the Common toolbar command in **Implicit Modelling**. For **Cut** select
   the cylinder first, then the gyroid. The task panel shows the operation,
   inputs and geometric tolerance. Tick **Build solid** to request native
   solids with classification and volume bounds on the first build.
3. Press **OK** to build. **Cancel** while a task is running leaves the document
   unchanged. A successful operation creates one live result linked to the
   inputs. The panel can hide them on success. Use the tree to change the
   hidden inputs, or undo to restore their visibility.
4. Select the cylinder wall, gyroid surface, a rim or a vertex. Check the
   **Trim result** properties for the number of retained regions, topology
   counts and surface and curve error bounds. If the cylinder extends beyond
   the finite field domain, enlarge that domain or move the cylinder inside it.

The [Stage 2 contract](stage-2-native-geometry.md) lists the supported solids,
contact cases and failure conditions. In particular, a selected implicit
boundary from an arbitrary previous Boolean cannot replace the original
field recipe. Ordinary B-Rep pairs keep the standard Part implementation.

## Edit a drilled plate

Run `bash tools/launch_demo.sh --native-plate`. The conventional input is
an 8 × 8 × 7 mm plate drilled by two 1 mm radius cylinders. **FirstCut** and
**SecondCut** are ordinary Part cuts. Their result and the gyroid feed the
visible **Native Common boundary**. The initial result has 21 faces, 60 edges
and 40 vertices, including chart seams.

![Gyroid Common with the two-bore plate after reopening the FreeCAD file](images/stage2-plate.png)

1. In the tree expand **SecondCut** and **FirstCut**. Select **FirstBore**
   and change **Radius** to 0.85 mm. The retained material extends into the
   annulus uncovered by the smaller tool.
2. Select **Native Common boundary**. Switch **Operation** to **Cut** and
   inspect the opposite side of the gyroid. Both bores remain open.
3. Keep each cylinder tall enough to pass through the plate. A **Height**
   of 6 mm leaves a blind bore. The feature reports the unsupported input
   and discards its previous geometry. Restore 9 mm to recover.

## Other gyroid commands

- **Add native gyroid solid (10 mm cube)** opens the existing restricted
  [solid workflow](live-native-solids.md). A successful build creates the
  editable **Gyroid** field, its **GyroidDomain** box, a **Native Common
  boundary** and **Gyroid solid** in one undo step. The three sources are
  hidden. This path performs additional geometry and solid validation.
  Editing the source field updates the domain through expressions.
- **Add gyroid (10 mm cube)** creates one `Implicit::Feature` for field-only
  preview. Its Data tab exposes dimensions, period, level and placement.
  The View tab controls the visualization resolution. Select a primitive field
  and a box with the standard Part commands for the earlier solid factory.
  The workbench's dedicated trim commands explicitly request a boundary.
- The **Native Implicit** workbench remains available for earlier examples
  and experimental operations. Both workbenches use the fork.

The separate OCCT 7.9 compatibility build exposes only **Add gyroid (10 mm
cube)** in the focused workbench. That button creates the editable field.
Use the matched OCCT 8 build for the boundary and solid commands.

## User workbench directory

`workbench/ImplicitModelling/InitGui.py` is the lightweight user entry point.
The local copy belongs in
`~/.local/share/FreeCAD/v27-1/Mod/ImplicitModelling/InitGui.py`.
The fork registers this workbench in-tree as well. Registration is idempotent.
The user entry point reports a warning when the fork core is unavailable.
