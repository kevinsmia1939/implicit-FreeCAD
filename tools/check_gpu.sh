#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -eu
cd "$(dirname "$0")/.."
export FC_GPU_CHECK="$(mktemp -d "$PWD/build-freecad-occt8/gpu-check-XXXXXX")"
export FREECAD_USER_HOME="$FC_GPU_CHECK"
echo "Results in $FC_GPU_CHECK"
ulimit -c 0
timeout 90 build-freecad-occt8/bin/FreeCAD "$PWD/tools/check_gpu.py" >"$FC_GPU_CHECK/freecad.log" 2>&1 || {
    tail -12 "$FC_GPU_CHECK/freecad.log"
    cat "$FC_GPU_CHECK/result.txt" 2>/dev/null || true
    exit 1
}
cat "$FC_GPU_CHECK/result.txt"
grep -qx PASS "$FC_GPU_CHECK/result.txt"
