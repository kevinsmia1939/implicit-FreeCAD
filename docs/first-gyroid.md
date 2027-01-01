# Create your first gyroid in FreeCAD

Make a **10 × 10 × 10 mm gyroid** and save it as one editable solid.
Use this fork of FreeCAD with the **Implicit Modelling** workbench.

[Run the Linux AppImage](TRY_IT.md#run-the-linux-appimage),
[open the five-page PDF tutorial](gyroid-tutorial.pdf) or
[download the four editable models](../examples/gyroids/README.md).

## Create the shape

1. Choose **File → New** or press **Ctrl+N**.
2. In the workbench selector at the top, choose **Implicit Modelling**.
3. Open the **Implicit Modelling** menu in the menu bar. Click the first
   item, **Add editable gyroid boundary (10 mm cube)**.

   ![The first item highlighted in the Implicit Modelling menu](images/first-gyroid-menu.png)

Wait for the shape to appear. You should see one **Gyroid boundary** in
the **Model** tree. If you see four objects, press **Ctrl+Z** and repeat
step 3. **Add native gyroid solid** creates the four-object version.
If the row says only **Gyroid**, you created a field. Its settings are
in the **Data** tab. Use the first menu item in step 3 for this tutorial.

## Make it a solid

4. Double-click **Gyroid boundary** in the tree to open **Edit native geometry**.
   You can also select the row once and choose
   **Implicit Modelling → Edit native geometry**.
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

## Extrude a flat face with Part

1. Reopen **First-Gyroid.FCStd**. In **Implicit Modelling**, click the
   larger flat region on top of the 10 mm cube. Only that region should
   turn blue. Each flat region is a separate face, called a cap.
2. Choose **Implicit Modelling → Link a native edge, vertex or conventional cap**.
   The new **Native reference** links the selected cap to Part.
3. Switch to **Part** and choose **Part → Extrude**. In the **Shape**
   list select **Native reference**. Choose **Along normal**, set
   **Along** to **2 mm** and **Against** to **0 mm**. If the preview
   points inward, click **Reversed**.
4. Check **Create solid** and click **OK**. You now have a separate
   extension. Select **Extrude** and edit **Data → Length Fwd** to
   change its length. Save a separate copy with **File → Save As**.

![A 2 mm extension shown in orange on the top cap](images/gyroid-cap-result.png)

Part Extrude requires a conventional face. It cannot directly extrude
the curved implicit wall. Compare your result with the
[finished extension](../examples/gyroids/Gyroid-Cap-Extrusion.FCStd).

See the [workbench guide](implicit-modelling-workbench.md) for more settings
and an example using a cylinder.
