#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
# Build the native fork with the standard Linux workbenches. Use --without-bim to omit BIM.
set -euo pipefail

implicit_project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$implicit_project_dir"
implicit_build_dir="$implicit_project_dir/build-freecad-occt8"
implicit_kernel_dir="$implicit_project_dir/build-occt-implicit"
# Make staged Python dependencies visible to CMake as well as FreeCAD.
export PYTHONPATH="$implicit_build_dir/lib${PYTHONPATH:+:$PYTHONPATH}"
implicit_build_only=false
implicit_build_bim=ON
while (( $# )); do
    case "$1" in
        --build-only) implicit_build_only=true ;;
        --without-bim) implicit_build_bim=OFF ;;
        --) shift; break ;;
        *) break ;;
    esac
    shift
done

# FreeCAD's FindOCC checks the complete set of imported toolkits at configure
# time. Refresh the OCCT source manifests and build the linked targets first.
cmake -S OCCT -B "$implicit_kernel_dir" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_MODULE_ApplicationFramework=ON -DBUILD_MODULE_DataExchange=ON \
  -DBUILD_MODULE_Visualization=ON -DBUILD_MODULE_Draw=OFF \
  -DUSE_RAPIDJSON=ON \
  -DCMAKE_JOB_POOLS=occt_link=1 -DCMAKE_JOB_POOL_LINK=occt_link
cmake --build "$implicit_kernel_dir" --parallel 2 --target \
  TKFillet TKMesh TKShHealing TKXSBase TKBool TKBO TKTopAlgo TKGeomAlgo \
  TKOffset TKPrim TKHLR TKFeat TKExpress TKDESTEP TKDEIGES TKDEGLTF TKDESTL \
  TKBin TKBinL TKCAF TKXCAF TKLCAF TKVCAF TKCDF TKMeshVS TKService TKV3d TKRWMesh

# Previous focused builds cached these workbenches as OFF. Restore FreeCAD's
# defaults while keeping compiler, dependency and toolchain paths intact.
PYTHONPATH="$implicit_build_dir/Ext${PYTHONPATH:+:$PYTHONPATH}" \
cmake -S FreeCAD -B "$implicit_build_dir" -G Ninja \
  -DFREECAD_OCCT_BUILD_DIR="$implicit_kernel_dir" \
  -DIMPLICIT_OCCT_SOURCE_DIR="$implicit_project_dir/OCCT" \
  -DFREECAD_PARALLEL_COMPILE_JOBS=2 -DFREECAD_PARALLEL_LINK_JOBS=1 \
  -UBUILD_ADDONMGR -UBUILD_ASSEMBLY -UBUILD_CAM -UBUILD_DRAFT \
  -UBUILD_FEM -UBUILD_FLAT_MESH -UBUILD_HELP -UBUILD_IMPORT \
  -UBUILD_INSPECTION -UBUILD_MATERIAL -UBUILD_MEASURE -UBUILD_MESH \
  -UBUILD_MESH_PART -UBUILD_OPENSCAD -UBUILD_PART -UBUILD_PART_DESIGN \
  -UBUILD_PLOT -UBUILD_POINTS -UBUILD_REVERSEENGINEERING -UBUILD_ROBOT \
  -UBUILD_SHOW -UBUILD_SKETCHER -UBUILD_SPREADSHEET -UBUILD_START \
  -UBUILD_SURFACE -UBUILD_TECHDRAW -UBUILD_TEST -UBUILD_TUX -UBUILD_WEB \
  -UENABLE_DEVELOPER_TESTS -UFREECAD_USE_3DCONNEXION_LEGACY \
  -DBUILD_GUI=ON -DBUILD_IMPLICIT=ON -DBUILD_BIM="$implicit_build_bim"

cmake --build "$implicit_build_dir" --parallel 2

if [[ "$implicit_build_bim" == OFF ]]; then
    # CMake can leave a previously built Python workbench in Mod. Skip it
    # at startup without removing any files from the existing build.
    set -- --disable-addon BIM "$@"
fi
if [[ "$implicit_build_only" == false ]]; then
    exec "$implicit_build_dir/bin/FreeCAD" "$@"
fi
