# Native dispatch from Part Boolean commands

Part Common, Cut and Fuse inspect the representations before generic
shape conversion. Select two whole objects. Common accepts either order.
For a primitive field use the conventional solid first in Cut. For
qualified material, Cut retains the usual base-minus-tool order.
The default tolerance is 0.1 mm.

| Selection | Result |
| --- | --- |
| Two ordinary B-Reps | Standard Part operation |
| Identity-placed primitive gyroid and an axis-aligned box on the existing solid path | Linked native boundary source and separately validated solid |
| Editable one-object gyroid or a primitive sphere with a supported solid | Linked trim with optional solid validation |
| Primitive gyroid and a supported curved or other non-box carrier | Linked trim with optional solid validation |
| Qualified editable gyroid, trim or composed material with one conventional solid | Common or native-first Cut. Reverse Cut needs the conventional solid inside the native carrier. |
| Two qualified materials with the same placed equation and side | Common, Cut or Fuse when the reduced carrier remains supported |

The [Stage 4 material path](stage-4-freecad-integration.md#choose-a-boolean)
uses only conventional carriers in OCCT's ordinary Boolean algorithm. It
then constructs the native topology from the equation and the new carrier.
The task defaults to **Build solid**. A previously qualified trim may
drive further live operations. The [drilled gyroid](../examples/native_material.py)
uses a Common followed by a Cut. Invoke `ImplicitMaterial.create` for this
operation in Python. Raw factory objects such as `Part::Compound` and
`Part::Cut` require conventional shape inputs.

Use the dedicated Common and Cut commands in **Implicit Modelling** to request
the mixed trim path explicitly, including for a box. In that task,
check **Build solid** to request [Stage 3 validation](stage-3-native-solids.md)
before publication. The default creates a boundary. **Build Solid** can
also be changed later on the linked feature. A valid carrier must fit
entirely in the field domain. See the [carrier and sign rules](stage-2-native-geometry.md#what-the-boundary-represents).
The asynchronous task checks operand identity and immutable input records again
before publishing, and cancels outstanding work on closure. Its history maps
the actual input faces, edges and vertices to the retained topology.

## Earlier solid path

Boundary preparation and solid validation run as two cancellable private worker
jobs. No document geometry or transaction is created while they run. Successful
publication creates a live boundary source and native solid, and hides operands
in one undo transaction. The existing source/solid validation and background
recompute policies remain authoritative. Generated display meshes are transient;
the result has native Geometry rather than Part Shape.

Settings, operand fingerprints, document lifetime and transaction ownership are
checked before publication. Failures leave the task open for correction/retry.
The task never aborts an unrelated transaction. Cancellation discards private
results rather than publishing a partial boundary.

That earlier box-specific path rejects native solid and boundary operands,
a field-first Cut, mixed Fuse, subelements and arbitrary field graphs. The editable
gyroid works as a field operand because it retains its finite primitive recipe.
The [GUI trim regression](../FreeCAD/src/Mod/Implicit/Tests/native_trim_gui_smoke.py)
exercises the native Part command path with a cylinder and an edited gyroid.

The GUI regression is `part_boolean_gui_smoke.py`, registered as
`implicit_occt8_gui_part_boolean` in the OCCT 8 migration harness. Run with:

```sh
python3 tools/with_xvfb.py ctest --test-dir build-freecad-occt8/migration-tests \
  -R 'gui_(part_boolean|native_trim|trim_workbench|trim_material)$|trim_(material|part_dispatch)$' --output-on-failure
```

The [material tests](../FreeCAD/src/Mod/Implicit/Tests/native_trim_material_smoke.py)
check the reductions against independent classification and volume references.
The [workbench tests](../FreeCAD/src/Mod/Implicit/Tests/native_trim_material_gui_smoke.py)
exercise the three commands on linked instances, including rejection,
asynchronous updates, undo, redo and FCStd restore.
