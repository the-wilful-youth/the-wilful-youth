#!/usr/bin/env python3
"""Post-process Platane/snk SVGs to replace the snake with a pure-SVG pixel-art Pikachu + spark trail."""

import os
import re
import sys


def _pikachu_group() -> str:
    # 16x16 pixel-art Pikachu scaled 1.8x (~29x29px) centered on the 16x16 grid cell
    return (
        '<g class="s s0">'
        '<ellipse cx="8" cy="16" rx="12" ry="3.5" fill="#F8D030" opacity="0.4"/>'
        '<g transform="translate(-6.4,-8.0) scale(1.8)">'
        # dark outline behind ears & head for crisp contrast on light and dark themes
        '<rect x="1" y="0" width="4" height="4" rx="1" fill="#202020"/>'
        '<rect x="11" y="0" width="4" height="4" rx="1" fill="#202020"/>'
        '<rect x="2" y="3" width="12" height="12" rx="3" fill="#202020"/>'
        # lightning tail peeking on the left
        '<path d="M-1 9h2.5v2H3v2.5H0.5v-2H-1z" fill="#F8D030" stroke="#202020" stroke-width="0.6"/>'
        # ears (yellow base + black tips)
        '<rect x="2" y="0" width="2" height="2" fill="#202020"/>'
        '<rect x="12" y="0" width="2" height="2" fill="#202020"/>'
        '<rect x="2" y="2" width="3" height="2" fill="#F8D030"/>'
        '<rect x="11" y="2" width="3" height="2" fill="#F8D030"/>'
        # head & body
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
        '</g>'
    )


def _spark_group(cls: str, scale: float, opacity: float) -> str:
    # Small lightning bolt centered in the 16x16 cell, scaled down for trailing sparks
    tx = 8 * (1 - scale)
    ty = 8 * (1 - scale)
    return (
        f'<g class="s {cls}" opacity="{opacity}">'
        f'<path transform="translate({tx:.1f},{ty:.1f}) scale({scale})" '
        'd="M9 1L3 9h4l-1 6 7-8H9z" fill="#F8E030" stroke="#202020" stroke-width="0.8" stroke-linejoin="round"/>'
        '</g>'
    )


def convert_svg(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        svg = f.read()

    # Replace head rect (s0) with pure-SVG pixel-art Pikachu
    svg, count = re.subn(r'<rect class="s s0"[^>]*/>', _pikachu_group(), svg)
    if count == 0:
        raise RuntimeError(f'Could not find <rect class="s s0" .../> in {path}')

    # Replace trailing snake segments with fading lightning sparks
    trails = {"s1": (0.75, 0.85), "s2": (0.55, 0.50), "s3": (0.40, 0.25)}
    for cls, (sc, op) in trails.items():
        svg = re.sub(rf'<rect class="s {cls}"[^>]*/>', _spark_group(cls, sc, op), svg)

    # Remove any additional snake segments (s4+) if present
    svg = re.sub(r'<rect class="s s(?:[4-9]|[1-9]\d+)"[^>]*/>', "", svg)

    # Add a small pixel-art Ketchup bottle (Pikachu's favorite!) at the end of the progress bar
    ketchup = (
        '<g transform="translate(854,138)">'
        '<rect x="2" y="0" width="4" height="2" fill="#FFFFFF"/>'
        '<rect x="1" y="2" width="6" height="12" rx="1.5" fill="#E84830" stroke="#202020" stroke-width="0.8"/>'
        '<rect x="2" y="5" width="4" height="5" fill="#FFF8E8"/>'
        '<rect x="3" y="6.5" width="2" height="2" fill="#E84830"/>'
        '</g>'
    )
    svg = svg.replace("</svg>", f"{ketchup}</svg>")

    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(svg)
    os.replace(tmp, path)
    print(f"Converted {path} -> Pure-SVG Pikachu + spark trail + ketchup")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: pikachu_snake.py <svg_path> [<svg_path> ...]", file=sys.stderr)
        sys.exit(1)
    for p in sys.argv[1:]:
        convert_svg(p)
