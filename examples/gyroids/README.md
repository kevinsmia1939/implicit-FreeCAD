# Editable gyroid examples

These are the four models in the [illustrated tutorial](../../docs/gyroid-tutorial.pdf).
Download an FCStd file or [all four together](https://github.com/kevinsmia1939/implicit-FreeCAD/releases/download/v27.1.0-implicit.20261231/gyroid-examples.zip).
Launch [implicit-FreeCAD](../../docs/TRY_IT.md) and press **Ctrl+O**.
Each document has a single **Gyroid boundary** feature
with **Build solid** enabled. Let the document finish verifying before editing.

| Model | Period | Repeats along each edge | Total units | Faces |
| --- | ---: | ---: | ---: | ---: |
| [First-Gyroid.FCStd](First-Gyroid.FCStd) | 10 mm | 1 | 1 | 13 |
| [Gyroid-1000-10mm.FCStd](Gyroid-1000-10mm.FCStd) | 1 mm | 10 | 1,000 | 121 |
| [Gyroid-8000-10mm.FCStd](Gyroid-8000-10mm.FCStd) | 0.5 mm | 20 | 8,000 | 241 |

All four models use a 10 mm cube, level zero, **Common** and a 0.1 mm geometric
tolerance. Select the object and check **Data → Solid result**. You should
see **Solid Count** at **1** and **Solid Validated** at **Yes**.

Double-click the object to change **Period**, then click **Apply**.
Click **OK** to keep the result or **Cancel** to return to the saved
geometry. Use **File → Save As** to save a separate copy. To fit the
model to the window, press **V**, then **F**.

## Part Extrude example

[Gyroid-Cap-Extrusion.FCStd](Gyroid-Cap-Extrusion.FCStd) starts with
the 13-face, one-period gyroid. **Native reference** links its larger top
cap to **Extrude**, which creates a separate 2 mm solid. Select **Extrude**
and change **Data → Length Fwd** to edit the extension. See
[page 5 of the PDF](../../docs/gyroid-tutorial.pdf#page=5) for the selection
and dialog settings.

See the [repeat guide](../../docs/periodic-gyroids.md) for measured
times, geometric bounds and limits. These documents require this fork’s
native property types. Their field definitions remain editable after reopening.
