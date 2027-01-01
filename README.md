# implicit-FreeCAD

A FreeCAD fork for implicit modelling. Create gyroids from editable fields,
select their faces, edges and vertices, and combine them with conventional CAD solids.

**Progress** — The native FreeCAD and OCCT 8.1 builds support validated solids,
selected Common and Cut operations, and up to 8,000 tested repeats in a 10 mm cube
at a 0.1 mm tolerance. The Linux preview includes BIM, FEM, CAM and Assembly.
IFC, SHP and direct Part extrusion of curved implicit walls remain unsupported.
[Roadmap](docs/roadmap.md) · [Test results](docs/periodic-gyroids.md)

## 1. Start the Linux preview

[Download the AppImage from GitHub Releases](https://github.com/kevinsmia1939/implicit-FreeCAD/releases).
Choose the newest Linux x86-64 AppImage. In your file manager, open its
properties, allow execution as a program and double-click the file.
For a terminal launch or a system without FUSE, see the [Linux guide](docs/TRY_IT.md).

## 2. Create a 10 mm gyroid

1. Press **Ctrl+N** and choose **Implicit Modelling** in the workbench selector.
2. Open **Implicit Modelling → Add editable gyroid boundary (10 mm cube)**.
3. Wait for one **Gyroid boundary** to appear in the Model tree.
   If you see four objects, undo and choose the first menu item.

![The editable gyroid command highlighted in the menu](docs/images/first-gyroid-menu.png)

## 3. Build and save a solid

Double-click **Gyroid boundary** in the tree. Check **Build solid** and click
**Apply**. When the preview reports **Solids 1**, click **OK**. You can now
select a face, an edge or a vertex in the 3D view.

![The solid preview and edit panel](docs/images/first-gyroid-solid.png)

Select the object and check **Data → Solid result**. **Solid Validated**
should read **Yes** and **Solid Count** should be **1**. Press **Ctrl+S** and
save the file as **First-Gyroid.FCStd**.

## 4. Repeat the pattern

Double-click the boundary again. Keep **Gyroid level** at zero, leave
**Build solid** checked and change **Period**. Click **Apply** to preview.

| Period | Units per edge | Total units |
| --- | ---: | ---: |
| 10 mm | 1 | 1 |
| 5 mm | 2 | 8 |
| 1 mm | 10 | 1,000 |
| 0.5 mm | 20 | 8,000 |

![An 8,000-unit gyroid inside the same cube](docs/images/gyroid-8000-10mm.png)

Click **Cancel** to return to the original gyroid or **OK** and
**File → Save As** to keep a second version.

## 5. Extrude a flat face with Part

Reopen **First-Gyroid.FCStd**. In **Implicit Modelling**, select the larger
flat region on the top of the cube. This planar face is called a cap.

![The selected top cap](docs/images/gyroid-cap-selection.png)

1. Choose **Implicit Modelling → Link a native edge, vertex or conventional cap**.
2. Switch to **Part → Extrude** and select **Native reference** in the shape list.
3. Choose **Along normal**, set **Along** to **2 mm** and **Against** to
   **0 mm**. Use **Reversed** if the preview points inward.
4. Check **Create solid** and click **OK**.

![The separate 2 mm extension shown in orange](docs/images/gyroid-cap-result.png)

Select **Extrude** and change **Data → Length Fwd** to adjust the extension.
The original gyroid stays editable.

[Printable guide](docs/gyroid-tutorial.pdf) · [Example models](examples/gyroids/README.md) ·
[Workbench guide](docs/implicit-modelling-workbench.md)

## Build from source

On a configured openSUSE x86-64 system, run `./tools/release-appimage.sh`
from a recursive checkout to build and test a local AppImage.
See [packaging and publishing](docs/TRY_IT.md#package-the-linux-appimage),
[development notes](DEVELOPMENT.md) and the [handoff](docs/HANDOFF.md).

## License

Project code is licensed under **LGPL-2.1-or-later**, matching FreeCAD. The
[LICENSE](LICENSE) contains the same LGPL 2.1 text as `FreeCAD/LICENSE`.
Upstream and third-party components retain their own license notices,
including the OCCT submodule.

