#!/usr/bin/env python3
"""Post-process Platane/snk SVGs to replace the snake with a pixel-art Pikachu."""

import re
import sys

# 16x16 pixel-art Pikachu centered on the 16x16 grid cell (translated by keyframes on .s.s0)
PIKACHU_GROUP = (
    '<g class="s s0">'
    # subtle dark outline behind ears & head for contrast on both light and dark themes
    '<rect x="1" y="0" width="4" height="4" rx="1" fill="#202020"/>'
    '<rect x="11" y="0" width="4" height="4" rx="1" fill="#202020"/>'
    '<rect x="2" y="3" width="12" height="12" rx="3" fill="#202020"/>'
    # lightning tail peeking on the left
    '<path d="M0 10h2v2h1v2H1v-2H0z" fill="#C89818"/>'
    # ears (yellow base + black tips)
    '<rect x="2" y="0" width="2" height="2" fill="#202020"/>'
    '<rect x="12" y="0" width="2" height="2" fill="#202020"/>'
    '<rect x="2" y="2" width="3" height="2" fill="#F8D030"/>'
    '<rect x="11" y="2" width="3" height="2" fill="#F8D030"/>'
    # head
    '<rect x="4" y="4" width="8" height="2" fill="#F8D030"/>'
    '<rect x="3" y="6" width="10" height="6" fill="#F8D030"/>'
    '<rect x="4" y="12" width="8" height="2" fill="#F8D030"/>'
    # eyes with white highlight
    '<rect x="5" y="7" width="2" height="2" fill="#202020"/>'
    '<rect x="5" y="7" width="1" height="1" fill="#FFFFFF"/>'
    '<rect x="9" y="7" width="2" height="2" fill="#202020"/>'
    '<rect x="10" y="7" width="1" height="1" fill="#FFFFFF"/>'
    # nose & cute mouth
    '<rect x="7.5" y="9" width="1" height="1" fill="#202020"/>'
    '<rect x="6" y="11" width="1" height="1" fill="#202020"/>'
    '<rect x="9" y="11" width="1" height="1" fill="#202020"/>'
    '<rect x="7" y="11.5" width="2" height="1" fill="#202020"/>'
    # red cheeks
    '<rect x="3" y="10" width="2" height="2" fill="#E84830"/>'
    '<rect x="11" y="10" width="2" height="2" fill="#E84830"/>'
    '</g>'
)


def convert_svg(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        svg = f.read()

    # Replace head rect (s0) with Pikachu group
    svg, count = re.subn(r'<rect class="s s0"[^>]*/>', PIKACHU_GROUP, svg)
    if count == 0:
        raise RuntimeError(f"Could not find <rect class=\"s s0\" .../> in {path}")

    # Remove trailing snake body segments (s1..sN)
    svg = re.sub(r'<rect class="s s[1-9]\d*"[^>]*/>', "", svg)

    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Converted {path} -> Pikachu")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: pikachu_snake.py <svg_path> [<svg_path> ...]", file=sys.stderr)
        sys.exit(1)
    for p in sys.argv[1:]:
        convert_svg(p)
