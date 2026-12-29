#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -euo pipefail
implicit_project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
implicit_gui_binary="$implicit_project_dir/build-freecad-implicit/bin/FreeCAD"
export QT_QPA_PLATFORM=xcb
implicit_demo_script="$implicit_project_dir/examples/interactive_demo.py"
export IMPLICIT_DEMO_SOLID=0
while [[ $# -gt 0 ]]; do
    case "$1" in
        --occt8) implicit_gui_binary="${IMPLICIT_OCCT8_GUI:-$implicit_project_dir/build-freecad-occt8/bin/FreeCAD}"; shift ;;
        --native-references|--native-material)
            implicit_gui_binary="${IMPLICIT_OCCT8_GUI:-$implicit_project_dir/build-freecad-occt8/bin/FreeCAD}"
            implicit_demo_script="$implicit_project_dir/examples/native_${1#--native-}.py"
            shift ;;
        --native-gyroid|--native-trim|--native-plate)
            implicit_gui_binary="${IMPLICIT_OCCT8_GUI:-$implicit_project_dir/build-freecad-occt8/bin/FreeCAD}"
            implicit_demo_script="$implicit_project_dir/examples/native_trim.py"
            export IMPLICIT_TRIM_DEMO="${1#--native-}"
            shift ;;
        --solid) export IMPLICIT_DEMO_SOLID=1; shift ;;
        --live-part) implicit_demo_script="$implicit_project_dir/examples/live_part_demo.py"; shift ;;
        --background) export IMPLICIT_BACKGROUND_MESHING=1; shift ;;
        *) break ;;
    esac
done
if [[ "$IMPLICIT_DEMO_SOLID" == 1 && "$implicit_demo_script" != */native_trim.py ]]; then
    echo "Use --solid with --native-gyroid, --native-trim or --native-plate." >&2
    exit 2
fi
if [[ ! -x "$implicit_gui_binary" ]]; then
    echo "Native FreeCAD executable missing: $implicit_gui_binary" >&2
    echo "See docs/build-dependencies-opensuse.md for build instructions." >&2
    exit 1
fi
exec "$implicit_gui_binary" --safe-mode "$implicit_demo_script" "$@"
