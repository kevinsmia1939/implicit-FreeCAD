#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -euo pipefail
cd "$(dirname -- "$0")/.."
root=$PWD
repo=kevinsmia1939/implicit-FreeCAD
publish=false
version=$(date -u +%Y.%m.%d)
summary='Native gyroid editing, repeating solids and mixed CAD workflows in the BIM-enabled Linux preview.'
usage() {
    echo "Usage: $0 [--revision N] [--publish] [--summary 'Short release summary']"
}
while (( $# )); do
    case "$1" in
        --publish) publish=true ;;
        --revision)
            [[ ${2:-} =~ ^[1-9][0-9]*$ && $version != *.*.*.* ]] || { usage >&2; exit 2; }
            version+=".$2"; shift ;;
        --summary)
            [[ -n ${2:-} && $2 != *$'\n'* && ${#2} -le 300 ]] || { usage >&2; exit 2; }
            summary=$2; shift ;;
        --help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
    shift
done
tag=v$version
output="$root/build-appimage/output"
name="implicit-FreeCAD-$version-Linux-x86_64.AppImage"
image="$output/$name"
mkdir -p "$output" "$root/build-appimage/logs"
log=$(mktemp "$root/build-appimage/logs/$version.XXXXXXXX")
echo "Build log: $log"
trap 'echo "Failed at line $LINENO. See $log" >&2; tail -n 10 "$log" >&2' ERR
if [[ -e "$image" || -L "$image" ]]; then
    echo "Already built $image. Use --revision N for a new build." >&2
    exit 1
fi
commit=$(git rev-parse HEAD)
check_source() {
    local status
    status=$(git status --porcelain --ignore-submodules=none)
    [[ $(git rev-parse HEAD) == "$commit" && -z "$status" ]] ||
        { echo 'Commit or set aside local changes before publishing.' >&2; exit 1; }
    [[ $(gh api "repos/$repo/commits/main" --jq .sha) == "$commit" ]] ||
        { echo "Push this commit to $repo main before publishing." >&2; exit 1; }
}
if $publish; then
    check_source
    tags=$(git ls-remote --tags "https://github.com/$repo.git" "refs/tags/$tag")
    drafts=$(gh api --paginate "repos/$repo/releases" --jq '.[].tag_name')
    if [[ -n $tags ]] || grep -Fxq "$tag" <<<"$drafts"; then
        echo "Release $tag exists. Use --revision N." >&2; exit 1
    fi
fi
echo "Building OCCT and FreeCAD for $tag"
modules=$(git submodule status --recursive)
if grep -q '^-' <<<"$modules"; then
    if grep -q '^[+U]' <<<"$modules"; then
        echo 'Resolve the changed submodule revisions before initializing missing modules.' >&2
        exit 1
    fi
    git submodule update --init --recursive >>"$log" 2>&1
fi
./build-full-freecad.sh --build-only >>"$log" 2>&1
echo 'Packaging AppImage'
APPIMAGE_CALVER="$version" ./tools/build-appimage.sh "$output" >>"$log" 2>&1
echo 'Checking workbenches and native geometry'
profile=$(mktemp -d "$root/build-appimage/profile.XXXXXXXX")
(
    export HOME="$profile" FREECAD_USER_HOME="$profile" XDG_CONFIG_HOME="$profile/config"
    export XDG_CACHE_HOME="$profile/cache" XDG_DATA_HOME="$profile/data"
    export APPIMAGE_EXTRACT_AND_RUN=1 PYTHONDONTWRITEBYTECODE=1
    unset SESSION_MANAGER DBUS_SESSION_BUS_ADDRESS
    if [[ -f /usr/share/glvnd/egl_vendor.d/50_mesa.json ]]; then
        export __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/50_mesa.json
        export __GLX_VENDOR_LIBRARY_NAME=mesa
    fi
    for test in tools/check_workbenches.py tools/appimage/check_geometry.py; do
        timeout -k 10s 300s python3 tools/with_xvfb.py dbus-run-session -- \
            "$image" --safe-mode "$root/$test"
    done
    grep -q '^Activated [0-9]* workbenches' "$log"
    grep -q '^Packaged geometry checks passed' "$log"
) >>"$log" 2>&1
# Only this run's temporary test preferences are disposable.
rm -rf -- "${profile:?}"
digest=$(sha256sum "$image" | cut -d' ' -f1)
echo "Verified $image"
echo "SHA256 $digest"
if $publish; then
    check_source
    echo "Creating GitHub preview $tag"
    id=$(gh api --method POST "repos/$repo/releases" -f tag_name="$tag" \
        -f target_commitish="$commit" -f name="implicit-FreeCAD $version" \
        -f body="$summary" -F draft=true -F prerelease=true --jq .id)
    [[ $id =~ ^[0-9]+$ ]]
    echo "Draft $id. Uploading $name"
    gh release upload "$tag" "$image" --repo "$repo"
    gh api "repos/$repo/releases/$id" | python3 -IB -c '
import json, sys
r = json.load(sys.stdin)
tag, commit, name, digest = sys.argv[1:]
asset, = r["assets"]
if not (r["draft"] and r["prerelease"] and r["tag_name"] == tag
        and r["target_commitish"] == commit and asset["name"] == name
        and asset["state"] == "uploaded" and asset["digest"] == "sha256:" + digest):
    sys.exit("Draft verification failed. Check the draft in GitHub.")
' "$tag" "$commit" "$name" "$digest"
    gh api --method PATCH "repos/$repo/releases/$id" -f tag_name="$tag" \
        -f target_commitish="$commit" -F draft=false -F prerelease=true \
        -f make_latest=false --jq .html_url
fi
