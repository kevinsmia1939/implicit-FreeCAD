#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
# Package the completed, BIM-enabled openSUSE x86-64 build. No system install.
set -euo pipefail

root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
cd "$root"
build="$root/build-freecad-occt8"
work="$root/build-appimage"
tools="$work/tools"
output=${1:-"$work/output"}

if [[ "$output" == --help ]]; then
    echo "Usage: $0 [OUTPUT_DIRECTORY]"
    exit 0
fi
if (( $# > 1 )); then
    echo "Usage: $0 [OUTPUT_DIRECTORY]" >&2
    exit 2
fi
if [[ $(uname -sm) != "Linux x86_64" ]]; then
    echo 'This packager targets x86-64 Linux.' >&2
    exit 1
fi
python3 -IB -c 'import sys, rpm; assert sys.version_info[:2] == (3, 13)'
for option in BUILD_GUI BUILD_IMPLICIT BUILD_BIM BUILD_FEM; do
    if ! grep -Fxq "$option:BOOL=ON" "$build/CMakeCache.txt"; then
        echo "Run ./build-full-freecad.sh --build-only first. Need $option enabled." >&2
        exit 1
    fi
done
native=$(git -C FreeCAD rev-parse HEAD)
kernel=$(git -C OCCT rev-parse --short=10 HEAD)
if ! grep -Fq "$native" "$build/src/Build/Version.h" ||
   ! grep -Fq "$kernel" "$root/build-occt-implicit/include/opencascade/Standard_Version.hxx" ||
   ! grep -Fxq "FREECAD_OCCT_BUILD_DIR:PATH=$root/build-occt-implicit" "$build/CMakeCache.txt"; then
    echo 'Rebuild FreeCAD with the current native revision and matching OCCT 8 build.' >&2
    exit 1
fi
version=${APPIMAGE_CALVER:-$(date -u +%Y.%m.%d)}
if [[ ! "$version" =~ ^[0-9]{4}\.[0-9]{2}\.[0-9]{2}(\.[1-9][0-9]*)?$ ]]; then
    echo 'Expected YYYY.MM.DD or YYYY.MM.DD.N' >&2
    exit 2
fi
name="implicit-FreeCAD-$version-Linux-x86_64.AppImage"
mkdir -p "$output" "$tools"
output=$(cd -- "$output" && pwd -P)
if [[ -e "$output/$name" || -L "$output/$name" ]]; then
    echo "Refusing to overwrite $output/$name. Choose a new output directory." >&2
    exit 1
fi
stage=$(mktemp -d "$work/stage.XXXXXXXX")
echo "Staging in $stage"

# Download only the portable packaging tools. Verify cached files as well.
# The continuous releases move. A future version needs its own reviewed pins.
fetch() {
    local filename="$1" digest="$2" url="$3" tmp="$stage/$1"
    if [[ ! -f "$tools/$filename" ]]; then
        curl --fail --silent --show-error --location --retry 4 --proto '=https' \
            --proto-redir '=https' -H 'Accept: application/octet-stream' -o "$tmp" "$url"
        echo "$digest  $tmp" | sha256sum --check
        mv -n -- "$tmp" "$tools/$filename"
    fi
    echo "$digest  $tools/$filename" | sha256sum --check
}
fetch appimagetool-x86_64.AppImage e8c1169c4af66c3184d7ee110713d4be04befe671fa358e2c1591ee840553b03 \
    https://api.github.com/repos/AppImage/appimagetool/releases/assets/715388534
fetch runtime-x86_64 617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46 \
    https://api.github.com/repos/AppImage/type2-runtime/releases/assets/657374641
fetch type2-runtime-license aa154fc9070614bbe7921f89db11efd1dba7a1f3a41685958110e2230f9c0ca1 \
    https://raw.githubusercontent.com/AppImage/type2-runtime/fedfad51acc2860b2916a1eef32ba4a500ff31ef/LICENSE
chmod u+x "$tools/appimagetool-x86_64.AppImage" "$tools/runtime-x86_64"

mkdir "$stage/AppDir"
DESTDIR="$stage/AppDir" cmake --install "$build" --prefix /usr --strip > "$stage/install.log"
python3 -IBu tools/appimage/stage.py "$stage/AppDir" > "$stage/packaging.log"
grep -E '^(Native dependencies|Recorded |Mapped )' "$stage/packaging.log"
ARCH=x86_64 VERSION="$version" APPIMAGE_EXTRACT_AND_RUN=1 \
    "$tools/appimagetool-x86_64.AppImage" --runtime-file "$tools/runtime-x86_64" \
    -n --comp zstd --mksquashfs-opt=-processors --mksquashfs-opt=2 \
    --mksquashfs-opt=-no-progress --mksquashfs-opt=-Xcompression-level \
    --mksquashfs-opt=18 "$stage/AppDir" "$stage/$name"
"$stage/$name" --appimage-version
mv -n -- "$stage/$name" "$output/$name"
test ! -e "$stage/$name"
sha256sum "$output/$name"
# The new private stage holds a second, uncompressed copy of the image.
# Keep diagnostics on failure and leave the logs available after success.
rm -rf -- "${stage:?}/AppDir"
