#!/usr/bin/env python3
"""Generate Pikachu's Thunderbolt Arena — a 100% Pikachu-themed live GitHub contribution SVG.

Replaces the sparse Platane/snk grid with an animated retro battle scene:
  Pikachu (left platform) fires an animated Thunderbolt beam across your
  real contribution skyline toward a Ketchup bottle (right platform),
  backed by a live GBA-style HUD (LV, EXP bar, streak, best day).

Usage:
  GITHUB_TOKEN=... python3 pokemon/_tools/pikachu_arena.py dist/pokemon
  python3 pokemon/_tools/pikachu_arena.py /tmp/preview --demo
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

PALETTE = {
    "k": "#1E1B18",  # outline / ear tips / eyes / mouth
    "y": "#F8D030",  # Pikachu yellow
    "l": "#FFF27A",  # highlight yellow
    "d": "#D49B1A",  # shadow amber
    "r": "#E84830",  # cheeks / ketchup red
    "p": "#FF7A66",  # ketchup highlight
    "b": "#6E3E1C",  # tail base brown
    "w": "#FFFFFF",  # eye shine / cap
    "c": "#F8F0D8",  # cream label
}

# 22x20 pixel-art Pikachu facing slightly right (ready to launch Thunderbolt)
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

# 9x15 pixel-art Ketchup Bottle (Pikachu's favorite prize!)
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

# Tiny 7x6 pixel heart above the ketchup bottle
HEART_SPRITE = [
    ".rr.rr.",
    "rprrrpr",
    "rrrrrrr",
    ".rrrrr.",
    "..rrr..",
    "...r...",
]

THEMES = {
    "dark": dict(
        bg="#11161F",
        sky_top="#161D2B",
        sky_bot="#1E2738",
        frame="#F8D030",
        inner_border="#2C384E",
        plat_top="#2F4056",
        plat_edge="#202B3B",
        hud_bg="#182030",
        hud_border="#35445E",
        ink="#FFF6DC",
        muted="#8A97B0",
        bar_empty="#222C3E",
        bar_low="#8A6414",
        bar_mid="#F8D030",
        bar_high="#FF8844",
        bar_peak="#E84830",
        beam="#FFF066",
        beam_glow="#F8B820",
        cyan="#54D8FF",
        grid="#253044",
        badge_bg="#2A3548",
    ),
    "light": dict(
        bg="#FFF7E4",
        sky_top="#FFFDF4",
        sky_bot="#F5E9C8",
        frame="#1E1B18",
        inner_border="#D8C89E",
        plat_top="#E8D8A8",
        plat_edge="#C4AE76",
        hud_bg="#F3E7C6",
        hud_border="#C8B480",
        ink="#1E1B18",
        muted="#6E6146",
        bar_empty="#E4D6B2",
        bar_low="#E8B848",
        bar_mid="#F8D030",
        bar_high="#F07838",
        bar_peak="#E84830",
        beam="#F8C818",
        beam_glow="#E87820",
        cyan="#1898C8",
        grid="#E0D2AE",
        badge_bg="#E8D8B0",
    ),
}


def render_grid(grid, scale, ox=0, oy=0):
    """Run-length merge horizontal pixels with +0.35 overlap so zero hairlines appear."""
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
            w = (c - start) * scale + 0.5
            parts.append(
                f'<rect x="{ox + start * scale:g}" y="{oy + r * scale:g}" '
                f'width="{w:g}" height="{scale + 0.5:g}" fill="{PALETTE[ch]}"/>'
            )
    return "".join(parts)


def fetch_calendar(token):
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "pikachu-arena"},
    )
    cal = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return days, cal["totalContributions"]


def demo_calendar():
    today = dt.date.today()
    # Realistic pattern matching an active student/builder year
    pattern = [
        0, 0, 1, 0, 2, 0, 0, 3, 1, 0, 0, 4, 2, 0,
        1, 0, 0, 2, 5, 3, 1, 0, 2, 6, 4, 2, 0, 3,
        1, 4, 7, 5, 2, 0, 1, 3, 6, 9, 4, 2, 1, 0,
        2, 5, 8, 12, 6, 3, 1, 2, 4, 7, 10, 5, 3, 6,
    ]
    days = []
    for i in range(168):  # 24 weeks
        cnt = pattern[i % len(pattern)] + (1 if i > 120 and i % 3 == 0 else 0)
        days.append(((today - dt.timedelta(days=167 - i)).isoformat(), cnt))
    return days, sum(c for _, c in days) + 420


def compute_stats(days, total_year):
    streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        streak += 1
        idx -= 1
    best_day = max((c for _, c in days), default=0)
    # Level scales smoothly with total yearly contributions
    level = max(1, total_year // 25)
    exp_ratio = (total_year % 25) / 25
    return streak, best_day, level, exp_ratio


def bucket_weeks(days, n_buckets=24):
    """Aggregate recent days into n_buckets equal groups so bars stay bold & readable."""
    span = n_buckets * 7
    recent = days[-span:]
    if len(recent) < span:
        recent = [("", 0)] * (span - len(recent)) + recent
    buckets = []
    for i in range(n_buckets):
        chunk = recent[i * 7 : (i + 1) * 7]
        buckets.append(sum(c for _, c in chunk))
    return buckets


def build_beam_path(x0, x1, y_mid, buckets, max_b, y_floor, max_h):
    """Create a crackling Thunderbolt path arching cleanly above every contribution bar."""
    pts = [(x0, y_mid)]
    span = x1 - x0
    n = 16
    for i in range(1, n):
        frac = i / n
        x = x0 + span * frac
        b_idx = min(len(buckets) - 1, int(frac * len(buckets)))
        local_max = max(buckets[max(0, b_idx - 2) : min(len(buckets), b_idx + 3)])
        h = (local_max / max_b) * max_h
        # Guarantee generous clearance above the tallest nearby bar
        target_y = min(y_mid, y_floor - h - 22)
        jitter = -5 if i % 2 == 1 else 3
        pts.append((x, max(36.0, target_y + jitter)))
    pts.append((x1, y_mid))
    return " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))


def render(days, total_year, variant="dark"):
    t = THEMES[variant]
    W, H = 860, 276
    streak, best_day, level, exp_ratio = compute_stats(days, total_year)
    buckets = bucket_weeks(days, n_buckets=24)
    max_b = max(max(buckets), 1)
    peak_idx = buckets.index(max(buckets))

    # Arena layout
    ax, ay, aw, ah = 14, 14, W - 28, 192
    # Left Pikachu platform
    px_cx, plat_y = 92, ay + 160
    # Right Ketchup platform
    kx_cx = W - 92
    # Center contribution skyline
    sx0, sx1 = 186, W - 186
    y_floor = ay + 162
    max_h = 84

    # Sprite positions
    p_scale = 4.6
    p_ox = px_cx - (22 * p_scale) / 2
    p_oy = plat_y - 20 * p_scale + 4

    k_scale = 4.6
    k_ox = kx_cx - (9 * k_scale) / 2
    k_oy = plat_y - 15 * k_scale + 2

    beam_x0 = p_ox + 17.5 * p_scale
    beam_x1 = k_ox + 4
    beam_y = p_oy + 10.5 * p_scale
    beam_d = build_beam_path(beam_x0, beam_x1, beam_y, buckets, max_b, y_floor, max_h)

    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Pikachu Thunderbolt Arena: {total_year} contributions this year, Level {level}, {streak}-day streak, best {best_day}/day">',
        f'<title>Pikachu Thunderbolt Arena — LV.{level} ({total_year} commits)</title>',
        '<defs>'
        f'<linearGradient id="sky-{variant}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{t["sky_top"]}"/>'
        f'<stop offset="100%" stop-color="{t["sky_bot"]}"/>'
        '</linearGradient>'
        '</defs>',
        '<style>'
        '.pk-zap{stroke-dasharray:18 10;animation:pkZap 0.9s linear infinite}'
        '.pk-pulse{animation:pkPulse 1.2s ease-in-out infinite alternate}'
        '.pk-float{animation:pkFloat 1.8s ease-in-out infinite}'
        '.pk-run{animation:pkRun 9s ease-in-out infinite}'
        '.pk-flip{transform-box:fill-box;transform-origin:center;animation:pkFlip 9s steps(1,end) infinite}'
        '@keyframes pkZap{from{stroke-dashoffset:56}to{stroke-dashoffset:0}}'
        '@keyframes pkPulse{from{opacity:0.25}to{opacity:0.8}}'
        '@keyframes pkFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}'
        '@keyframes pkRun{'
        '0%{transform:translate(0px,0px)}'
        '7%{transform:translate(95px,-18px)}'
        '14%{transform:translate(190px,0px)}'
        '21%{transform:translate(285px,-22px)}'
        '28%{transform:translate(380px,0px)}'
        '35%{transform:translate(475px,-18px)}'
        '42%{transform:translate(568px,0px)}'
        '48%{transform:translate(568px,-12px)}'
        '50%{transform:translate(568px,0px)}'
        '57%{transform:translate(475px,-18px)}'
        '64%{transform:translate(380px,0px)}'
        '71%{transform:translate(285px,-22px)}'
        '78%{transform:translate(190px,0px)}'
        '85%{transform:translate(95px,-18px)}'
        '92%{transform:translate(0px,0px)}'
        '96%{transform:translate(0px,-10px)}'
        '100%{transform:translate(0px,0px)}'
        '}'
        '@keyframes pkFlip{'
        '0%,49.9%{transform:scaleX(1)}'
        '50%,99.9%{transform:scaleX(-1)}'
        '}'
        '@media (prefers-reduced-motion:reduce){.pk-zap,.pk-pulse,.pk-float,.pk-run,.pk-flip{animation:none}}'
        '</style>',
        # Outer frame
        f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="12" fill="{t["bg"]}" stroke="{t["frame"]}" stroke-width="3"/>',
        # Arena backdrop
        f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="8" fill="url(#sky-{variant})" stroke="{t["inner_border"]}" stroke-width="2"/>',
        # Subtle horizon grid lines behind the skyline
        *[f'<line x1="{sx0}" y1="{y_floor - k * 28}" x2="{sx1}" y2="{y_floor - k * 28}" stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="3 5"/>' for k in (1, 2, 3)],
        # Header badge inside arena
        pixel_text("PIKACHU  THUNDERBOLT  ARENA", ax + 18, ay + 16, scale=1.8, fill=t["bar_mid"] if variant == "dark" else "#B87408"),
        pixel_text("LAST 24 WEEKS", W - ax - 18, ay + 18, scale=1.3, fill=t["muted"], anchor="end"),
    ]

    # Subtle twinkling pixel stars in upper arena
    for sx, sy in ((230, 52), (340, 38), (470, 48), (585, 36), (650, 58)):
        o.append(f'<rect class="pk-pulse" x="{sx}" y="{sy}" width="4" height="4" rx="1" fill="{t["bar_mid"]}"/>')

    # Platforms (left Pikachu, right Ketchup)
    for cx in (px_cx, kx_cx):
        o.append(f'<ellipse cx="{cx}" cy="{plat_y + 6}" rx="64" ry="14" fill="{t["plat_edge"]}"/>')
        o.append(f'<ellipse cx="{cx}" cy="{plat_y}" rx="62" ry="12" fill="{t["plat_top"]}" stroke="{t["inner_border"]}" stroke-width="1.5"/>')

    # Contribution skyline pillars (24 bold weekly bars)
    b_step = (sx1 - sx0) / len(buckets)
    b_w = max(10, b_step - 5)
    for i, val in enumerate(buckets):
        bx = sx0 + i * b_step + (b_step - b_w) / 2
        if val == 0:
            o.append(f'<rect x="{bx:g}" y="{y_floor - 4}" width="{b_w:g}" height="4" rx="1.5" fill="{t["bar_empty"]}"/>')
            continue
        bh = max(8, (val / max_b) * max_h)
        frac = val / max_b
        col = t["bar_peak"] if i == peak_idx else (t["bar_high"] if frac >= 0.72 else (t["bar_mid"] if frac >= 0.35 else t["bar_low"]))
        o.append(f'<rect x="{bx:g}" y="{y_floor - bh:g}" width="{b_w:g}" height="{bh:g}" rx="2.5" fill="{col}"/>')
        # Subtle bright cap highlight on each bar
        o.append(f'<rect x="{bx + 1.5:g}" y="{y_floor - bh + 1.5:g}" width="{max(2, b_w - 3):g}" height="3" rx="1" fill="#FFFFFF" opacity="0.32"/>')

    # Baseline under skyline
    o.append(f'<line x1="{sx0 - 4}" y1="{y_floor}" x2="{sx1 + 4}" y2="{y_floor}" stroke="{t["inner_border"]}" stroke-width="2"/>')

    # Animated Thunderbolt beam arching across the skyline from Pikachu to Ketchup
    o.append(f'<path d="{beam_d}" fill="none" stroke="{t["beam_glow"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="0.35"/>')
    o.append(f'<path class="pk-zap" d="{beam_d}" fill="none" stroke="{t["beam"]}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')

    # Animated moving Pikachu hopping across the arena toward the Ketchup bottle and back
    o.append(f'<g class="pk-run">'
             f'<circle class="pk-pulse" cx="{px_cx}" cy="{p_oy + 48}" r="42" fill="{t["bar_mid"]}"/>'
             f'<g class="pk-flip">{render_grid(PIKACHU_SPRITE, p_scale, p_ox, p_oy)}'
             f'<circle class="pk-pulse" cx="{p_ox + 5.0 * p_scale:g}" cy="{p_oy + 11.0 * p_scale:g}" r="6.5" fill="#FF6040"/>'
             f'<circle class="pk-pulse" cx="{p_ox + 16.0 * p_scale:g}" cy="{p_oy + 11.0 * p_scale:g}" r="6.5" fill="#FF6040"/>'
             '</g></g>')

    # Ketchup bottle goal on right platform + floating pixel heart
    o.append(f'<circle class="pk-pulse" cx="{kx_cx}" cy="{k_oy + 36}" r="36" fill="{t["bar_peak"]}"/>')
    o.append(render_grid(KETCHUP_SPRITE, k_scale, k_ox, k_oy))
    o.append(f'<g class="pk-float">{render_grid(HEART_SPRITE, 3.2, kx_cx - 11.2, k_oy - 26)}</g>')

    # Bottom GBA Battle HUD
    hy, hh = 216, 46
    o.append(f'<rect x="{ax}" y="{hy}" width="{aw}" height="{hh}" rx="8" fill="{t["hud_bg"]}" stroke="{t["hud_border"]}" stroke-width="2"/>')

    # Left: Name + Level + EXP bar
    o.append(pixel_text(f"PIKACHU  LV.{level}", ax + 18, hy + 10, scale=1.5, fill=t["ink"]))
    exp_x, exp_y, exp_w, exp_h = ax + 18, hy + 28, 178, 9
    o.append(f'<rect x="{exp_x}" y="{exp_y}" width="{exp_w}" height="{exp_h}" rx="3" fill="{t["bar_empty"]}" stroke="{t["hud_border"]}" stroke-width="1"/>')
    o.append(f'<rect x="{exp_x + 2}" y="{exp_y + 2}" width="{max(6, (exp_w - 4) * exp_ratio):g}" height="{exp_h - 4}" rx="1.5" fill="{t["cyan"]}"/>')

    # Center: Key live stats
    stats_txt = f"{total_year} COMMITS   {streak}D STREAK   BEST {best_day}/DAY"
    o.append(pixel_text(stats_txt, W / 2 + 24, hy + 17, scale=1.4, fill=t["muted"], anchor="middle"))

    # Right: Move badge
    bw, bh = 152, 26
    bx_m = W - ax - bw - 14
    by_m = hy + (hh - bh) / 2
    o.append(f'<rect x="{bx_m}" y="{by_m:g}" width="{bw}" height="{bh}" rx="5" fill="{t["badge_bg"]}" stroke="{t["bar_mid"]}" stroke-width="1.8"/>')
    o.append(pixel_text("THUNDERBOLT", bx_m + bw / 2, by_m + 7, scale=1.4, fill=t["bar_mid"] if variant == "dark" else "#9E6406", anchor="middle"))

    o.append("</svg>")
    return "".join(o)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    days, total_year = demo_calendar() if "--demo" in sys.argv else fetch_calendar(os.environ["GITHUB_TOKEN"])
    outputs = {
        "pikachu-arena-dark.svg": render(days, total_year, "dark"),
        "pikachu-arena-light.svg": render(days, total_year, "light"),
    }
    for fname, content in outputs.items():
        p = os.path.join(out, fname)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        xml.dom.minidom.parse(p)
    print(f"pikachu arena ok: {len(outputs)} SVGs, {total_year} yearly contributions")


if __name__ == "__main__":
    main()
