#!/usr/bin/env python3
"""Post-process Platane/snk SVGs to replace the snake with an animated Pikachu + electric spark trail."""

import base64
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PIKACHU_GIF = os.path.join(HERE, "pikachu.gif")


def _pikachu_group(b64_gif: str) -> str:
    return (
        '<g class="s s0">'
        # subtle electric ground glow under Pikachu
        '<ellipse cx="8" cy="14" rx="11" ry="3.5" fill="#F8D030" opacity="0.45"/>'
        # animated Pikachu sprite (50x46 aspect ratio, crisp pixel rendering)
        f'<image x="-10" y="-12" width="36" height="33" style="image-rendering:pixelated" '
        f'href="data:image/gif;base64,{b64_gif}"/>'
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
    with open(PIKACHU_GIF, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    with open(path, encoding="utf-8") as f:
        svg = f.read()

    # Replace head rect (s0) with animated Pikachu sprite
    svg, count = re.subn(r'<rect class="s s0"[^>]*/>', _pikachu_group(b64), svg)
    if count == 0:
        raise RuntimeError(f'Could not find <rect class="s s0" .../> in {path}')

    # Replace trailing snake segments with fading lightning sparks
    trails = {"s1": (0.75, 0.85), "s2": (0.55, 0.50), "s3": (0.40, 0.25)}
    for cls, (sc, op) in trails.items():
        svg = re.sub(rf'<rect class="s {cls}"[^>]*/>', _spark_group(cls, sc, op), svg)

    # Remove any additional snake segments (s4+) if present
    svg = re.sub(r'<rect class="s s(?:[4-9]|[1-9]\d+)"[^>]*/>', "", svg)

    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(svg)
    os.replace(tmp, path)
    print(f"Converted {path} -> Animated Pikachu + spark trail")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: pikachu_snake.py <svg_path> [<svg_path> ...]", file=sys.stderr)
        sys.exit(1)
    for p in sys.argv[1:]:
        convert_svg(p)
