# Create your first gyroid in FreeCAD

Make a **10 × 10 × 10 mm gyroid** and save it as one editable solid.
Use this fork of FreeCAD with the **Implicit Modelling** workbench.

[Open the four-page PDF tutorial](gyroid-tutorial.pdf) or
[download the three editable models](../examples/gyroids/README.md).

## Create the shape

1. Choose **File → New** or press **Ctrl+N**.
2. In the workbench selector at the top, choose **Implicit Modelling**.
3. Open the **Implicit Modelling** menu in the menu bar. Click the first
   item, **Add editable gyroid boundary (10 mm cube)**.

   ![The first item highlighted in the Implicit Modelling menu](images/first-gyroid-menu.png)

Wait for the shape to appear. You should see one **Gyroid boundary** in
the **Model** tree. If you see four objects, press **Ctrl+Z** and repeat
step 3. **Add native gyroid solid** creates the four-object version.

## Make it a solid

4. Double-click **Gyroid boundary** in the tree to open **Edit native geometry**.
5. Check **Build solid** and leave the other settings unchanged. Click
   **Apply**. When **Solids 1** appears at the bottom of the panel, click
   **OK** to keep the solid.
6. Press **Ctrl+S** and save the document as **First-Gyroid.FCStd**.

![The 10 mm gyroid with Build solid checked and Solids 1 in the preview](images/first-gyroid-solid.png)

The tree still shows **Gyroid boundary**. To confirm the change, select it
and check **Data → Solid result**. **Solid Validated** should say **Yes**
and **Solid Count** should be **1**.

## Try a smaller pattern

Double-click **Gyroid boundary** again. Change **Period** from **10 mm**
to **5 mm** and click **Apply**. The pattern now repeats twice along each
axis inside the same cube. Click **Cancel** to keep your original gyroid
or **OK** to keep the new pattern.

For [1,000 units in the same cube](periodic-gyroids.md), set **Period**
to **1 mm** and leave **Gyroid level** at zero. Try **0.5 mm** for
**8,000 units**. Keep **Build solid** checked and use **File → Save As**
to preserve the original.

See the [workbench guide](implicit-modelling-workbench.md) for more settings
and an example using a cylinder.
