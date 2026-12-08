#!/usr/bin/env bash
# Make one design your live profile README: copies it to the repo root and repoints its asset paths.
# usage: pokemon/use.sh 04-emerald      (run from anywhere inside the repo)
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
D=${1:?usage: use.sh <design-folder, e.g. 04-emerald>}
SRC="$ROOT/pokemon/$D/README.md"
[ -f "$SRC" ] || { echo "no such design: $D"; ls -d "$ROOT"/pokemon/0*/ | xargs -n1 basename; exit 1; }
[ -f "$ROOT/README.md" ] && cp "$ROOT/README.md" "$ROOT/README.backup.md" && echo "backed up current README -> README.backup.md"
sed -E -e "s#(src|srcset)=\"assets/#\1=\"pokemon/$D/assets/#g" -e "s#\]\(assets/#](pokemon/$D/assets/#g" "$SRC" > "$ROOT/README.md"
echo "README.md now uses $D — commit and push to publish."
