#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
# Build FreeCAD with the implicit core and selected workbenches.
set -euo pipefail

implicit_project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$implicit_project_dir"
implicit_build_jobs="$(nproc)"

# OCCT discovers new sources in package FILES.cmake lists at configure time.
cmake -S OCCT -B build-occt-implicit
cmake --build build-occt-implicit --target TKTopAlgo TKBO --parallel "$implicit_build_jobs"

cmake -S FreeCAD -B build-freecad-occt8 \
  -DFREECAD_OCCT_BUILD_DIR="$implicit_project_dir/build-occt-implicit" \
  -DFREECAD_PARALLEL_COMPILE_JOBS="$implicit_build_jobs" \
  -DFREECAD_PARALLEL_LINK_JOBS="$implicit_build_jobs" \
  -DBUILD_GUI=ON \
  -DBUILD_IMPLICIT=ON \
  -DBUILD_ASSEMBLY=OFF \
  -DBUILD_BIM=OFF \
  -DBUILD_CAM=OFF \
  -DBUILD_FEM=OFF \
  -DBUILD_INSPECTION=ON \
  -DBUILD_MESH_PART=ON \
  -DBUILD_FLAT_MESH=ON \
  -DBUILD_OPENSCAD=ON \
  -DBUILD_POINTS=ON \
  -DBUILD_REVERSEENGINEERING=OFF \
  -DBUILD_HELP=OFF \
  -DBUILD_WEB=OFF

cmake --build build-freecad-occt8 --parallel "$implicit_build_jobs"

exec "$implicit_project_dir/build-freecad-occt8/bin/FreeCAD" "$@"
