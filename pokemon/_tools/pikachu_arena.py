#!/usr/bin/env python3
"""Generate Pikachu's Route — a side-scrolling pixel-art world built from daily GitHub commits.

Every day in the last 35 days is a tile on Pikachu's path:
  - 0 commits     -> flat path tile
  - 1-3 commits   -> small grass tuft + flower
  - 4-9 commits   -> tall grass + berry
  - 10-19 commits -> glowing Thunder Stone crystal
  - 20+ commits   -> crackling Electric Spire (peak day gets a floating bolt!)

An animated pure-SVG Pikachu runs and hops along the trail toward a Ketchup bottle.

Usage:
  GITHUB_TOKEN=... python3 pokemon/_tools/pikachu_arena.py dist/pokemon
  python3 pokemon/_tools/pikachu_arena.py /tmp/preview --demo
  python3 pokemon/_tools/pikachu_arena.py /tmp/preview --json /tmp/real_cal.json
"""
import datetime as dt
import json
import os
import sys
import urllib.request
import xml.dom.minidom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixelfont import pixel_text

USER = "the-wilful-youth"
NUM_DAYS = 35

PALETTE = {
    "k": "#1E1B18",  # outline / eyes / ear tips
    "y": "#F8D030",  # Pikachu yellow
    "l": "#FFF27A",  # light yellow highlight
    "d": "#D49B1A",  # amber shadow
    "r": "#E84830",  # cheeks / ketchup / berry red
    "p": "#FF7A66",  # highlight coral
    "b": "#6E3E1C",  # brown tail base
    "w": "#FFFFFF",  # white shine
    "c": "#F8F0D8",  # cream label
    "g": "#30A860",  # emerald grass
    "h": "#68D888",  # bright grass tip
    "f": "#206838",  # dark grass shadow
    "e": "#54D8FF",  # electric cyan
}

# 22x20 pixel-art Pikachu (crisp, unmistakable silhouette)
PIKACHU_SPRITE = [
    ".kk..............kk...",
    "kkkk............kkkk..",
    "kyyk...........kyyyk..",
    "kyyyk.........kyyyyk..",
    ".kyyyk.kkkkk.kyyyyk...",
    "..kyyykyllllyyyyyk....",
    "...kyyllyyyyyyyyyk....",
    "...kyyyyyyyyyyyyyk....",
    "..kyyykwkyyyykwkyyk...",
    "..kyyykkkyyyykkyyyk...",
    "..kyrrkyyykyyykrrrk...",
    "..kyrryykkykkyyrryk...",
    "...kyyyydyyyyyydyk.kkk",
    "....kyyyyyyyyyyyk.kyyk",
    "...kyyydyyyyydyykkyyk.",
    "...kyyyyyyyyyyyykyyk..",
    "...kdyyyydyyydyykbbk..",
    "....kkyyyyyyyyyykbk...",
    ".....kdkk....kkdkk....",
    "......kk......kk......",
]

# 9x15 pixel-art Ketchup Bottle (goal on the right end!)
KETCHUP_SPRITE = [
    "...www...",
    "...www...",
    "..kkkkk..",
    ".krrprrk.",
    "krrpprrrk",
    "krcccccrk",
    "krcrcrcrk",
    "krcccccrk",
    "krcrcrcrk",
    "krcccccrk",
    "krrrrrrrk",
    "krrprrrrk",
    "krrrrrrrk",
    ".krrrrrk.",
    "..kkkkk..",
]

# Pixel landmarks for each daily commit tier
GRASS_SMALL = [
    "....h...",
    ".h.gy.h.",
    "hghggghg",
    "fggfggfg",
]

GRASS_TALL = [
    "..h..r..",
    ".hgh.p.h",
    "hgghhghg",
    "fggfggfg",
    "fgghggfg",
    "ffgfgfff",
]

THUNDER_STONE = [
    "...kk...",
    "..kllk..",
    ".klyydk.",
    "klyeeydk",
    "klyeyydk",
    ".kyydkk.",
    "..kddk..",
    "...kk...",
]

ELECTRIC_SPIRE = [
    "...kk...",
    "..kllk..",
    ".klrrlk.",
    "..kyyk..",
    ".klyydk.",
    ".kykkyk.",
    "klyeeedk",
    "kdyeeedk",
    "kkyddkkk",
    ".kdyydk.",
    ".kddddk.",
    "kddkkddk",
]

THEMES = {
    "dark": dict(
        bg="#0F141C",
        sky_top="#131B2B",
        sky_bot="#1E2C42",
        frame="#F8D030",
        inner_border="#2B394F",
        ground_top="#287848",
        ground_mid="#583E2A",
        ground_bot="#3A281A",
        ink="#FFF6DC",
        muted="#96A5BC",
        accent="#F8D030",
        star="#FFF27A",
        cloud="#263650",
        hud_bg="#141C28",
        peak="#E84830",
    ),
    "light": dict(
        bg="#FFF8E8",
        sky_top="#BCE6FF",
        sky_bot="#E8F6FF",
        frame="#1E1B18",
        inner_border="#406850",
        ground_top="#40B068",
        ground_mid="#A87848",
        ground_bot="#785030",
        ink="#1E1B18",
        muted="#5A6454",
        accent="#C87808",
        star="#FFF4A8",
        cloud="#FFFFFF",
        hud_bg="#F5EBD0",
        peak="#E84830",
    ),
}


def render_grid(grid, scale, ox=0, oy=0):
    """Run-length merge horizontal pixels with +0.45 overlap to prevent hairline seams."""
    parts = []
    for r, row in enumerate(grid):
        c = 0
        n = len(row)
        while c < n:
            ch = row[c]
            if ch == "." or ch not in PALETTE:
                c += 1
                continue
            start = c
            while c < n and row[c] == ch:
                c += 1
            w = (c - start) * scale + 0.45
            parts.append(
                f'<rect x="{ox + start * scale:g}" y="{oy + r * scale:g}" '
                f'width="{w:g}" height="{scale + 0.45:g}" fill="{PALETTE[ch]}"/>'
            )
    return "".join(parts)


def fetch_calendar(token):
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "pikachu-route"},
    )
    cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return days, cal["totalContributions"]


def demo_calendar():
    today = dt.date.today()
    counts = [
        0, 1, 2, 0, 0, 0, 5, 1, 0, 21,
        1, 0, 27, 67, 33, 15, 7, 22, 0, 0,
        1, 1, 1, 12, 4, 4, 19, 15, 2, 1,
        1, 18, 1, 4, 8,
    ]
    days = [((today - dt.timedelta(days=len(counts) - 1 - i)).isoformat(), c) for i, c in enumerate(counts)]
    return days, 741


def compute_streak(days):
    streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        streak += 1
        idx -= 1
    return streak


def render(all_days, total_year, variant="dark"):
    t = THEMES[variant]
    W, H = 860, 234
    days = all_days[-NUM_DAYS:]
    streak = compute_streak(all_days)
    best_day = max((c for _, c in all_days), default=0)
    peak_recent = max((c for _, c in days), default=0)
    peak_idx = [c for _, c in days].index(peak_recent) if peak_recent > 0 else -1

    # Scene geometry
    sx, sy, sw, sh = 14, 14, W - 28, 166
    path_x0, path_x1 = sx + 22, W - sx - 64
    ground_y = sy + 132
    tile_w = (path_x1 - path_x0) / len(days)

    # Moving Pikachu geometry (runs along ground_y from left tile to right Ketchup)
    p_scale = 2.0
    p_w = 22 * p_scale  # 44px
    p_h = 20 * p_scale  # 40px
    p_ox = path_x0 - 4
    p_oy = ground_y - p_h + 2
    run_dist = int(path_x1 - path_x0 - 20)

    # Build smooth hop-and-run keyframes across the 35-day trail
    hops = 12
    kf_lines = []
    for i in range(hops + 1):
        pct = (i / hops) * 46
        x = run_dist * (i / hops)
        y = -18 if i % 2 == 1 else 0
        kf_lines.append(f"{pct:.1f}%{{transform:translate({x:.0f}px,{y}px)}}")
    kf_lines.append(f"50%{{transform:translate({run_dist}px,-8px)}}")
    for i in range(hops + 1):
        pct = 54 + (i / hops) * 44
        x = run_dist * (1 - i / hops)
        y = -18 if i % 2 == 1 else 0
        kf_lines.append(f"{pct:.1f}%{{transform:translate({x:.0f}px,{y}px)}}")
    kf_lines.append("100%{transform:translate(0px,0px)}")
    run_kf = "".join(kf_lines)

    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Pikachu Route: last {NUM_DAYS} days of GitHub commits, {total_year} commits this year, {streak}-day streak, best {best_day} in a day">',
        f'<title>Pikachu\'s Route — {NUM_DAYS} days ({total_year} commits/yr)</title>',
        '<defs>'
        f'<linearGradient id="pksky-{variant}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{t["sky_top"]}"/>'
        f'<stop offset="100%" stop-color="{t["sky_bot"]}"/>'
        '</linearGradient>'
        f'<clipPath id="scene-clip-{variant}"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="8"/></clipPath>'
        '</defs>',
        '<style>'
        '.pk-run{animation:pkRun 14s linear infinite}'
        '.pk-flip{transform-box:fill-box;transform-origin:center;animation:pkFlip 14s steps(1,end) infinite}'
        '.pk-pulse{animation:pkPulse 1.3s ease-in-out infinite alternate}'
        '.pk-blink{animation:pkBlink 1.1s steps(2,end) infinite}'
        f'@keyframes pkRun{{{run_kf}}}'
        '@keyframes pkFlip{0%,49.9%{transform:scaleX(1)}50%,99.9%{transform:scaleX(-1)}}'
        '@keyframes pkPulse{from{opacity:0.3}to{opacity:0.9}}'
        '@keyframes pkBlink{0%,100%{opacity:1}50%{opacity:0.25}}'
        '@media (prefers-reduced-motion:reduce){.pk-run,.pk-flip,.pk-pulse,.pk-blink{animation:none}}'
        '</style>',
        # Outer frame
        f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="12" fill="{t["bg"]}" stroke="{t["frame"]}" stroke-width="3"/>',
        # Scene sky
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="8" fill="url(#pksky-{variant})" stroke="{t["inner_border"]}" stroke-width="2"/>',
        f'<g clip-path="url(#scene-clip-{variant})">',
    ]

    # Soft pixel clouds / twinkling stars
    for cx, cy in ((130, 56), (370, 48), (610, 62)):
        o.append(f'<rect x="{cx}" y="{cy}" width="44" height="10" rx="4" fill="{t["cloud"]}" opacity="0.75"/>')
        o.append(f'<rect x="{cx + 10}" y="{cy - 6}" width="24" height="8" rx="4" fill="{t["cloud"]}" opacity="0.75"/>')
    if variant == "dark":
        for stx, sty in ((88, 52), (242, 42), (318, 66), (484, 40), (552, 68), (702, 44), (776, 58)):
            o.append(f'<rect class="pk-pulse" x="{stx}" y="{sty}" width="3.5" height="3.5" fill="{t["star"]}"/>')

    # Header HUD inside sky
    o.append(pixel_text("PIKACHU'S ROUTE", sx + 18, sy + 14, scale=1.9, fill=t["accent"]))
    stats_str = f"{total_year}/YR   {streak}D STREAK   BEST {best_day}"
    o.append(pixel_text(stats_str, W - sx - 18, sy + 17, scale=1.35, fill=t["ink"], anchor="end"))

    # Ground layers (emerald turf + pixel dirt path)
    o.append(f'<rect x="{sx}" y="{ground_y}" width="{sw}" height="8" fill="{t["ground_top"]}"/>')
    o.append(f'<rect x="{sx}" y="{ground_y + 8}" width="{sw}" height="14" fill="{t["ground_mid"]}"/>')
    o.append(f'<rect x="{sx}" y="{ground_y + 22}" width="{sw}" height="20" fill="{t["ground_bot"]}"/>')
    # Subtle turf stepping stones
    for i in range(len(days)):
        tx = path_x0 + i * tile_w
        if i % 2 == 0:
            o.append(f'<rect x="{tx + 2:g}" y="{ground_y + 10}" width="{tile_w - 4:g}" height="4" rx="1" fill="{t["ground_bot"]}" opacity="0.35"/>')

    # Daily commit landmarks along the trail!
    for i, (date_str, cnt) in enumerate(days):
        cx = path_x0 + i * tile_w + tile_w / 2
        if cnt == 0:
            continue
        if cnt <= 3:
            sp, sc = GRASS_SMALL, 2.0
        elif cnt <= 9:
            sp, sc = GRASS_TALL, 2.3
        elif cnt <= 19:
            sp, sc = THUNDER_STONE, 2.4
        else:
            sp, sc = ELECTRIC_SPIRE, 2.8
        sw_px = len(sp[0]) * sc
        sh_px = len(sp) * sc
        ox_sp = cx - sw_px / 2
        oy_sp = ground_y - sh_px + 2
        o.append(render_grid(sp, sc, ox_sp, oy_sp))

        # Champion floating lightning bolt + count badge over the peak day!
        if i == peak_idx:
            bolt_y = oy_sp - 22
            o.append(
                f'<path class="pk-blink" transform="translate({cx - 7:g},{bolt_y:g}) scale(0.95)" '
                'd="M9 1L3 9h4l-1 6 7-8H9z" fill="#FFF066" stroke="#1E1B18" stroke-width="1" stroke-linejoin="round"/>'
            )
            o.append(pixel_text(str(cnt), cx, bolt_y - 12, scale=1.15, fill=t["peak"], anchor="middle"))

    # Ketchup bottle waiting at the end of the trail (TODAY)
    k_sc = 2.6
    kx = W - sx - 44
    ky = ground_y - 15 * k_sc + 2
    o.append(f'<circle class="pk-pulse" cx="{kx + 4.5 * k_sc:g}" cy="{ky + 8 * k_sc:g}" r="22" fill="{t["peak"]}"/>')
    o.append(render_grid(KETCHUP_SPRITE, k_sc, kx, ky))

    # Animated moving Pikachu running across the daily commit landmarks!
    o.append(
        f'<g class="pk-run">'
        f'<g class="pk-flip">'
        f'<ellipse class="pk-pulse" cx="{p_ox + p_w / 2:g}" cy="{ground_y + 1}" rx="20" ry="4" fill="#F8D030"/>'
        f'{render_grid(PIKACHU_SPRITE, p_scale, p_ox, p_oy)}'
        f'</g></g>'
    )

    o.append("</g>")  # end scene clip

    # Bottom bar: date range + mini icon legend
    by = sy + sh + 16
    d_start = dt.date.fromisoformat(days[0][0]).strftime("%d %b").upper()
    d_mid = dt.date.fromisoformat(days[len(days) // 2][0]).strftime("%d %b").upper()
    o.append(pixel_text(d_start, path_x0, by, scale=1.2, fill=t["muted"]))
    o.append(pixel_text(d_mid, (path_x0 + path_x1) / 2, by, scale=1.2, fill=t["muted"], anchor="middle"))
    o.append(pixel_text("TODAY", path_x1 + 26, by, scale=1.2, fill=t["accent"], anchor="end"))

    # Compact legend strip centered cleanly below the dates
    ly = by + 18
    items = [
        (GRASS_SMALL, 1.4, "1-3"),
        (GRASS_TALL, 1.2, "4-9"),
        (THUNDER_STONE, 1.15, "10-19"),
        (ELECTRIC_SPIRE, 0.9, "20+"),
    ]
    lx = 260
    for sp, sc, label in items:
        sh_p = len(sp) * sc
        o.append(render_grid(sp, sc, lx, ly - sh_p + 8))
        o.append(pixel_text(label, lx + len(sp[0]) * sc + 5, ly - 1, scale=1.05, fill=t["muted"]))
        lx += 94

    o.append("</svg>")
    return "".join(o)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if "--demo" in sys.argv:
        days, total_year = demo_calendar()
    elif "--json" in sys.argv:
        jpath = sys.argv[sys.argv.index("--json") + 1]
        cal = json.load(open(jpath))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
        total_year = cal["totalContributions"]
    else:
        days, total_year = fetch_calendar(os.environ["GITHUB_TOKEN"])

    outputs = {
        "pikachu-arena-dark.svg": render(days, total_year, "dark"),
        "pikachu-arena-light.svg": render(days, total_year, "light"),
    }
    for fname, content in outputs.items():
        p = os.path.join(out, fname)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        xml.dom.minidom.parse(p)
    print(f"pikachu route ok: {len(outputs)} SVGs, {total_year} yearly contributions")


if __name__ == "__main__":
    main()
