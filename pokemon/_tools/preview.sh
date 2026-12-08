#!/usr/bin/env bash
# Render a design's README the way GitHub does (GitHub markdown API + GitHub's CSS), screenshot light + dark.
# usage: preview.sh <design-dir> [width=1000] [height=4200]
# Output-branch URLs (snake, activity) are mapped to pokemon/_preview/output so previews work before the first workflow run.
set -euo pipefail
DIR=$(cd "$1" && pwd); W=${2:-1000}; H=${3:-4200}
ROOT=$(cd "$(dirname "$0")/.." && pwd); PRE="$ROOT/_preview"; NAME=$(basename "$DIR"); mkdir -p "$PRE"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUTURL="https://raw.githubusercontent.com/the-wilful-youth/the-wilful-youth/output/"
md=$(sed "s#$OUTURL#__OUT__/#g" "$DIR/README.md")
body=$(gh api markdown -f mode=markdown -f text="$md" | sed -e "s#\"__OUT__/#\"file://$PRE/output/#g" \
  -e "s#src=\"assets/#src=\"file://$DIR/assets/#g" -e "s#srcset=\"assets/#srcset=\"file://$DIR/assets/#g")
for mode in light dark; do
  bg=$([ $mode = dark ] && echo "#0d1117" || echo "#ffffff")
  cat > "$PRE/$NAME-$mode.html" <<EOF
<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown-$mode.min.css">
<style>body{background:$bg;margin:0}.markdown-body{box-sizing:border-box;max-width:900px;margin:0 auto;padding:32px}</style>
</head><body><article class="markdown-body">$body</article></body></html>
EOF
  flag=$([ $mode = dark ] && echo "--force-dark-mode" || echo "")
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-prefers-reduced-motion $flag --allow-file-access-from-files \
    --virtual-time-budget=20000 --window-size=$W,$H --screenshot="$PRE/$NAME-$mode-$W.png" "file://$PRE/$NAME-$mode.html" 2>/dev/null
  echo "$PRE/$NAME-$mode-$W.png"
done
