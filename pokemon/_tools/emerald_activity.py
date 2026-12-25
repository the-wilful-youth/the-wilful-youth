#!/usr/bin/env python3
"""Generate authentic Pokémon Emerald-style live GitHub activity widgets.

Outputs into OUT_DIR:
  - companion-plate.svg  (streak evolution status plate: Pichu / Pikachu / Raichu)
  - companion.gif        (matching official animated Gen V sprite from PokéAPI)
  - hoenn-island.svg     (3D isometric contribution island on Hoenn pixel-wave sea)
  - latest-move.svg      (1-line Emerald battle dialogue box with latest GitHub action)

Run by .github/workflows/pokemon-snake.yml:
  GITHUB_TOKEN=... python3 pokemon/_tools/emerald_activity.py dist/pokemon
Local preview:
  python3 pokemon/_tools/emerald_activity.py /tmp/out --json /tmp/real_cal.json --events /tmp/real_events.json
"""
import json
import os
import sys
import urllib.request
import xml.dom.minidom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixelfont import pixel_text, text_width

USER = "the-wilful-youth"
SPRITE_URL = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/versions/generation-v/black-white/animated/{}.gif"

# Exact Pokémon Emerald palette from pokemon/04-emerald/assets/build.py
INK    = "#18281C"
SHADOW = "#C8C4B0"
WHITE  = "#F8F8F0"
CREAM  = "#F8F0D8"
CREAM2 = "#E8E0C0"
EM     = "#30A860"
EMD    = "#206838"
EML    = "#70D890"
TEAL   = "#58806A"
TEALD  = "#283828"
RED    = "#E05038"
GOLD   = "#F8D048"
WATER  = "#4C9AC8"
WATER2 = "#6BB4DC"
SAND   = "#E8D8A0"


def R(x, y, w, h, fill):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"/>'


def cham(x, y, w, h, c, fill):
    return (
        f'<path d="M{x+c} {y}H{x+w-c}V{y+c}H{x+w}V{y+h-c}H{x+w-c}V{y+h}'
        f'H{x+c}V{y+h-c}H{x}V{y+c}H{x+c}Z" fill="{fill}"/>'
    )


def tbox(x, y, w, h, u=3, band=EM, inner=WHITE):
    return (
        cham(x, y, w, h, 2 * u, INK)
        + cham(x + u, y + u, w - 2 * u, h - 2 * u, 2 * u, band)
        + R(x + u * 2, y + u * 2, w - u * 4, u, EML if band == EM else CREAM2)
        + cham(x + 3 * u, y + 3 * u, w - 6 * u, h - 6 * u, u, INK)
        + cham(x + 4 * u, y + 4 * u, w - 8 * u, h - 8 * u, u, inner)
    )


def say(text, x, y, s=2, fill=INK, shadow=SHADOW, anchor="start"):
    out = ""
    if shadow:
        out += pixel_text(text, x + s, y + s, scale=s, fill=shadow, anchor=anchor)
    out += pixel_text(text, x, y, scale=s, fill=fill, anchor=anchor)
    return out


def shade(hex_col, factor):
    hex_col = hex_col.lstrip("#")
    r, g, b = int(hex_col[0:2], 16), int(hex_col[2:4], 16), int(hex_col[4:6], 16)
    return f"#{max(0, min(255, int(r*factor))):02x}{max(0, min(255, int(g*factor))):02x}{max(0, min(255, int(b*factor))):02x}"


def fetch_calendar(token):
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "emerald-activity"},
    )
    return json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def fetch_events(token):
    req = urllib.request.Request(
        f"https://api.github.com/users/{USER}/events/public?per_page=15",
        headers={"Authorization": f"bearer {token}", "User-Agent": "emerald-activity"},
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=20))
    except Exception:
        return []


def parse_latest_move(events):
    for e in events or []:
        repo = e.get("repo", {}).get("name", USER).split("/")[-1].upper()
        et = e.get("type", "")
        if et == "PullRequestEvent":
            act = e.get("payload", {}).get("action", "UPDATED").upper()
            return repo, f"PR {act}"
        if et == "PushEvent":
            commits = e.get("payload", {}).get("commits", [])
            if commits:
                return repo, "GIT PUSH"
            return repo, "COMMIT"
        if et == "ReleaseEvent":
            return repo, "RELEASE"
    return USER.upper(), "CODING"


def compute_stats(cal):
    all_days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    streak = 0
    idx = len(all_days) - 1
    if idx >= 0 and all_days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and all_days[idx][1] > 0:
        streak += 1
        idx -= 1
    best_day = max((c for _, c in all_days), default=0)
    total_year = cal["totalContributions"]
    return total_year, streak, best_day


def companion_info(streak, total_year):
    lv = max(1, total_year // 25)
    if streak >= 7:
        return 26, "RAICHU", lv
    if streak >= 1:
        return 25, "PIKACHU", lv
    return 172, "PICHU", lv


def render_companion_plate(comp_name, comp_lv, streak):
    W, H = 680, 108
    b = cham(0, 0, W, H, 8, INK) + cham(4, 4, W - 8, H - 8, 6, CREAM)
    b += R(8, 8, W - 16, 4, WHITE)
    b += say(f"{comp_name}  LV.{comp_lv}", 24, 18, s=3, fill=INK, shadow=CREAM2)
    b += pixel_text(f"STREAK {streak}D", W - 24, 22, scale=2, fill=EMD, anchor="end")
    b += cham(24, 54, W - 48, 22, 3, INK)
    b += pixel_text("EXP", 32, 59, scale=2, fill=GOLD)
    bar_x, bar_w = 88, W - 122
    b += R(bar_x, 59, bar_w, 12, WHITE)
    fill_w = max(8, int(bar_w * min(1.0, (streak % 7 or (7 if streak > 0 else 1)) / 7)))
    b += R(bar_x + 2, 61, fill_w - 4, 8, "#48D068" if streak >= 7 else "#F8D030")
    b += pixel_text("0D: PICHU  >  1-6D: PIKACHU  >  7D+: RAICHU", 24, 84, scale=1.4, fill=TEAL)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{comp_name} LV.{comp_lv} companion status, {streak}-day streak">'
        f"{b}</svg>"
    )


def render_hoenn_island(cal, total_year, best_day, num_weeks=22):
    W, H = 860, 324
    b = cham(0, 0, W, H, 10, INK) + cham(4, 4, W - 8, H - 8, 8, WATER)
    # Pixel wave ripples across Hoenn sea
    for ry in range(18, H - 16, 22):
        for rx in range(20 + (ry % 44), W - 40, 88):
            b += R(rx, ry, 24, 4, WATER2) + R(rx + 6, ry - 4, 12, 4, WATER2)

    # Header tag
    tag_w = text_width("HOENN ACTIVITY MAP", 2) + 34
    b += cham(18, 14, tag_w, 38, 4, INK) + cham(21, 17, tag_w - 6, 32, 4, EM)
    b += say("HOENN ACTIVITY MAP", 35, 25, s=2, fill=CREAM, shadow=EMD)

    # Top-right stats pill
    st_txt = f"{total_year} COMMITS  BEST {best_day}"
    sw = text_width(st_txt, 1.6) + 24
    b += cham(W - 18 - sw, 14, sw, 34, 4, INK) + cham(W - 15 - sw, 17, sw - 6, 28, 4, CREAM)
    b += pixel_text(st_txt, W - 30, 25, scale=1.6, fill=TEALD, anchor="end")

    weeks = cal["weeks"][-num_weeks:]
    # Carefully sized & raised so the entire island sits cleanly above the legend bar
    tw, th = 12.2, 6.1
    ox = W / 2 - (num_weeks - 7) * tw / 2
    oy = 94
    max_cnt = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=1)
    best_pt = None

    # Sandy beach border base under the island
    for wx in range(num_weeks):
        for dy in range(7):
            cx = ox + (wx - dy) * tw
            cy = oy + (wx + dy) * th + 8
            pts = f"{cx:.1f},{cy-th-2:.1f} {cx+tw+3:.1f},{cy:.1f} {cx:.1f},{cy+th+2:.1f} {cx-tw-3:.1f},{cy:.1f}"
            b += f'<polygon points="{pts}" fill="{SAND}" stroke="{INK}" stroke-width="0.6"/>'

    # Isometric terrain blocks
    for wx, w in enumerate(weeks):
        for dy, d in enumerate(w["contributionDays"]):
            cnt = d["contributionCount"]
            cx = ox + (wx - dy) * tw
            cy = oy + (wx + dy) * th
            if cnt == 0:
                col, h = "#A8D078", 5
            elif cnt <= 3:
                col, h = "#48B868", 11 + cnt * 2
            elif cnt <= 9:
                col, h = "#288848", 17 + (cnt ** 0.58) * 5
            elif cnt <= 19:
                col, h = "#F8D030", 23 + (cnt ** 0.58) * 6
            else:
                col, h = "#E85038", 27 + (cnt ** 0.58) * 6.5
            ty = cy - h
            top_p = f"{cx:.1f},{ty-th:.1f} {cx+tw:.1f},{ty:.1f} {cx:.1f},{ty+th:.1f} {cx-tw:.1f},{ty:.1f}"
            lft_p = f"{cx-tw:.1f},{ty:.1f} {cx:.1f},{ty+th:.1f} {cx:.1f},{cy+th:.1f} {cx-tw:.1f},{cy:.1f}"
            rgt_p = f"{cx+tw:.1f},{ty:.1f} {cx:.1f},{ty+th:.1f} {cx:.1f},{cy+th:.1f} {cx+tw:.1f},{cy:.1f}"
            b += f'<polygon points="{lft_p}" fill="{shade(col, 0.78)}" stroke="{INK}" stroke-width="0.5"/>'
            b += f'<polygon points="{rgt_p}" fill="{shade(col, 0.60)}" stroke="{INK}" stroke-width="0.5"/>'
            b += f'<polygon points="{top_p}" fill="{col}" stroke="{INK}" stroke-width="0.5"/>'
            if cnt == max_cnt and cnt > 0 and best_pt is None:
                best_pt = (cx, ty - th)

    if best_pt:
        bx, by = best_pt
        b += (
            f'<path class="blink" transform="translate({bx-6:.1f},{by-20:.1f}) scale(0.95)" '
            'd="M9 1L3 9h4l-1 6 7-8H9z" fill="#FFF066" stroke="#18281C" stroke-width="1" stroke-linejoin="round"/>'
        )
        b += say(str(max_cnt), bx, by - 35, s=1.5, fill=RED, shadow=CREAM, anchor="middle")

    # Classic cream legend bar
    b += cham(18, H - 46, W - 36, 32, 4, INK) + cham(21, H - 43, W - 42, 26, 3, CREAM)
    lx = 34
    for col, lbl in (("#A8D078", "0"), ("#48B868", "1-3"), ("#288848", "4-9"), ("#F8D030", "10-19"), ("#E85038", "20+")):
        b += R(lx, H - 36, 12, 12, INK) + R(lx + 1, H - 35, 10, 10, col)
        b += pixel_text(lbl, lx + 17, H - 35, scale=1.35, fill=TEALD)
        lx += 17 + len(lbl) * 9 + 22
    b += pixel_text(f"LAST {num_weeks} WEEKS", W - 34, H - 35, scale=1.35, fill=TEAL, anchor="end")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Hoenn Activity Map: {total_year} commits in the past year, peak {best_day} in a day">'
        '<style>.blink{animation:bk 1.1s steps(2,end) infinite}@keyframes bk{0%,100%{opacity:1}50%{opacity:0.35}}</style>'
        f"{b}</svg>"
    )


def render_latest_move(repo, move):
    W, H = 860, 82
    b = tbox(0, 0, W, H, u=3, band=EM, inner=WHITE)
    line = f"ANURAG USED {move} ON {repo}!"
    if len(line) > 46:
        line = line[:43] + "..."
    b += say(line, 30, 29, s=2.6, fill=INK, shadow=SHADOW)
    b += '<g class="blink">' + pixel_text("▼", W - 44, 46, scale=2.5, fill=RED) + "</g>"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{line}">'
        '<style>.blink{animation:bk 0.9s steps(2,end) infinite}@keyframes bk{0%,100%{opacity:1}50%{opacity:0}}</style>'
        f"{b}</svg>"
    )


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if "--json" in sys.argv:
        jpath = sys.argv[sys.argv.index("--json") + 1]
        cal = json.load(open(jpath))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        epath = sys.argv[sys.argv.index("--events") + 1] if "--events" in sys.argv else None
        events = json.load(open(epath)) if epath and os.path.exists(epath) else []
    else:
        token = os.environ["GITHUB_TOKEN"]
        cal = fetch_calendar(token)
        events = fetch_events(token)

    total_year, streak, best_day = compute_stats(cal)
    comp_id, comp_name, comp_lv = companion_info(streak, total_year)
    repo, move = parse_latest_move(events)

    svgs = {
        "companion-plate.svg": render_companion_plate(comp_name, comp_lv, streak),
        "hoenn-island.svg": render_hoenn_island(cal, total_year, best_day),
        "latest-move.svg": render_latest_move(repo, move),
    }
    for fname, content in svgs.items():
        p = os.path.join(out, fname)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        xml.dom.minidom.parse(p)

    # Download matching official animated Gen V sprite so README updates automatically
    gif_path = os.path.join(out, "companion.gif")
    if "--no-download" not in sys.argv:
        req = urllib.request.Request(SPRITE_URL.format(comp_id), headers={"User-Agent": "emerald-activity"})
        with urllib.request.urlopen(req, timeout=20) as resp, open(gif_path, "wb") as f:
            f.write(resp.read())

    print(f"emerald activity ok: {comp_name} LV.{comp_lv}, streak {streak}d, latest: {repo} ({move})")


if __name__ == "__main__":
    main()
