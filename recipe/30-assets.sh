#!/usr/bin/env bash
# Un-stub every git-LFS file in the installed build:
#   - the bundled asset .blend files (essentials brushes + geometry-node assets like
#     smooth_by_angle / procedural_hair), and
#   - the File > New app templates (2D Animation, Sculpting, Storyboarding, VFX, Video Editing).
# They are git-LFS-tracked; a GIT_LFS_SKIP_SMUDGE / partial clone leaves ~130-byte LFS POINTER stubs,
# which Blender reports as "Unrecognized file format": the brushes / geometry-node asset libraries are
# missing from the UI and File > New > <template> does not open the template.
# Fetches the real objects, then copies each one over its stub in the install tree, matched by the
# sha256 the stub carries. Copying instead of `ninja install` avoids relinking bin/blender, which
# would silently drop the jemalloc link added by 25-jemalloc.sh.
set -euo pipefail

: "${BLENDER_SRC:?set BLENDER_SRC to your patched blender v5.2.2 checkout}"
BLENDER_BUILD="${BLENDER_BUILD:-$HOME/blender-build/blender_bin}"
BIN="$BLENDER_BUILD/bin"

cd "$BLENDER_SRC"
# LFS endpoint must be projects.blender.org (the GitHub mirror 404s on Blender's LFS objects).
git config lfs.url >/dev/null 2>&1 || git config lfs.url https://projects.blender.org/blender/blender.git/info/lfs
git lfs pull --include="assets/**,scripts/startup/bl_app_templates_system/**"

# oid -> source path, for every LFS object now present in the worktree ("*" = full object).
declare -A SRC_OF
while read -r oid flag path; do
  [ "$flag" = "*" ] && SRC_OF[$oid]=$path
done < <(git lfs ls-files -l)

fixed=0; left=0
while IFS= read -r -d '' f; do
  grep -qs '^version https://git-lfs.github.com/spec/v1' "$f" || continue
  oid=$(sed -n 's/^oid sha256:\([0-9a-f]*\)$/\1/p' "$f")
  src=${SRC_OF[$oid]:-}
  if [ -n "$src" ] && [ "$(sha256sum < "$src" | cut -d' ' -f1)" = "$oid" ]; then
    cp "$src" "$f"
    fixed=$((fixed + 1)); echo "  fixed   ${f#"$BIN"/}"
  else
    left=$((left + 1)); echo "  STUB    ${f#"$BIN"/} (object not fetched)"
  fi
done < <(find "$BIN" -type f -size -1024c -print0)

echo "[30-assets] fixed=$fixed still_stub=$left (want still_stub=0)"
[ "$left" -eq 0 ]
