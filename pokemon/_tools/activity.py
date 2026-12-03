"""Self-hosted, themed 31-day contribution graph for each Pokémon design (01-pokedex, 04-emerald).

Replaces github-readme-activity-graph (its public instance returns HTTP 402).
Run by .github/workflows/pokemon-snake.yml:  python pokemon/_tools/activity.py dist/pokemon
Needs GITHUB_TOKEN (the Actions token is enough: it reads public contributions only).
Local preview without a token:  python activity.py OUT --demo
"""
import json, os, sys, urllib.request, datetime as dt
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(__file__))
from pixelfont import pixel_text

USER = "the-wilful-youth"
W, H = 840, 250
X0, X1, Y0, Y1 = 56, 812, 78, 206  # plot box

THEMES = {
    "01-pokedex": dict(title="ENCOUNTER LOG", sub="WILD COMMITS · LAST 31 DAYS", font="pixel", style="pixelbars",
                       bg="#9bbc0f", panel="#8bac0f", ink="#0f380f", mid="#306230", grid="#8bac0f", frame="#1a1a1a"),
    "04-emerald": dict(title="ROUTE LOG", sub="STEPS WALKED · LAST 31 DAYS", font="pixel", style="route",
                       bg="#f8f0d8", panel="#e8e0c0", ink="#283828", mid="#58806a", grid="#d8d0b0", accent="#30a860", frame="#406850"),
}

FONTS = {"mono": "'SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace",
         "sans": "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif",
         "serif": "Georgia,'Times New Roman',serif"}


def fetch(token):
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' % USER
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "pokemon-activity"})
    weeks = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    return days[-31:]


def demo():
    t = dt.date.today()
    return [((t - dt.timedelta(days=30 - i)).isoformat(), [0, 2, 5, 1, 0, 8, 3][i % 7] + (i // 7)) for i in range(31)]


def label(t, s, x, y, size, fill, anchor="start", weight="400"):
    if t["font"] == "pixel":
        return pixel_text(s, x, y - size, scale=max(1, round(size / 7)), fill=fill, anchor=anchor)
    return f'<text x="{x}" y="{y}" font-family="{FONTS[t["font"]]}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'


def render(name, days):
    t = THEMES[name]
    counts = [c for _, c in days]
    peak = max(max(counts), 1)
    total = sum(counts)
    step = (X1 - X0) / len(days)
    px = lambda i: X0 + step * i + step / 2
    py = lambda c: Y1 - (Y1 - Y0) * c / peak
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{escape(t["title"])}: {total} contributions in the last 31 days, peak {peak} in one day">',
         f'<title>{escape(t["title"])} — {total} contributions in 31 days</title>',
         '<style>.g{animation:g 1.2s ease-out both}@keyframes g{from{opacity:0}to{opacity:1}}'
         '@media (prefers-reduced-motion:reduce){.g{animation:none}}</style>']
    r = 0 if t["font"] == "pixel" else 10
    o.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="{r}" fill="{t["bg"]}" stroke="{t["frame"]}" stroke-width="4"/>')
    o.append(label(t, t["title"], 28, 40, 21 if t["font"] == "pixel" else 18, t["ink"], weight="700"))
    o.append(label(t, t["sub"], 28, 62, 14 if t["font"] == "pixel" else 12, t["mid"]))
    o.append(label(t, f"TOTAL {total}  PEAK {peak}" if t["font"] == "pixel" else f"total {total} · peak {peak}/day",
                   W - 28, 40, 14 if t["font"] == "pixel" else 13, t["ink"], anchor="end"))
    for k in range(5):  # grid
        y = Y0 + (Y1 - Y0) * k / 4
        dash = ' stroke-dasharray="2 4"' if t["style"] in ("line", "area") else ""
        o.append(f'<line x1="{X0}" y1="{y:g}" x2="{X1}" y2="{y:g}" stroke="{t["grid"]}" stroke-width="{2 if t["font"]=="pixel" else 1}"{dash}/>')
    g = ['<g class="g">']
    s = t["style"]
    if s == "pixelbars":  # stacked 6px blocks, like an LCD meter
        blk = 6
        for i, c in enumerate(counts):
            n = round((Y1 - Y0) * c / peak / (blk + 2))
            for b in range(n):
                g.append(f'<rect x="{px(i)-blk-2:g}" y="{Y1 - (b+1)*(blk+2):g}" width="{2*blk+4-4:g}" height="{blk}" fill="{t["ink"] if b < n-1 else t["mid"]}"/>')
    elif s == "bars":
        g.append(f'<defs><linearGradient id="b" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t["accent2"]}"/><stop offset="1" stop-color="{t["accent"]}"/></linearGradient></defs>')
        for i, c in enumerate(counts):
            h = (Y1 - Y0) * c / peak
            g.append(f'<rect x="{px(i)-step*0.32:g}" y="{Y1-h:g}" width="{step*0.64:g}" height="{max(h,2):g}" rx="3" fill="{"url(#b)" if c else t["grid"]}"/>')
    elif s in ("line", "area"):
        pts = " ".join(f"{px(i):.1f},{py(c):.1f}" for i, c in enumerate(counts))
        if s == "area":
            g.append(f'<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["accent2"]}" stop-opacity=".55"/><stop offset="1" stop-color="{t["accent2"]}" stop-opacity="0"/></linearGradient></defs>')
            g.append(f'<polygon points="{px(0):.1f},{Y1} {pts} {px(len(counts)-1):.1f},{Y1}" fill="url(#a)"/>')
        g.append(f'<polyline points="{pts}" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-linejoin="round"/>')
        for i, c in enumerate(counts):
            if c == peak:
                g.append(f'<circle cx="{px(i):.1f}" cy="{py(c):.1f}" r="4" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="2"/>')
    elif s == "route":  # each day is a tile on a path; taller grass = more steps
        for i, c in enumerate(counts):
            x = px(i) - step / 2 + 2
            g.append(f'<rect x="{x:g}" y="{Y1-8}" width="{step-4:g}" height="8" fill="{t["frame"]}"/>')
            h = int((Y1 - Y0 - 16) * c / peak) // 8 * 8
            if h:
                g.append(f'<rect x="{x+4:g}" y="{Y1-8-h:g}" width="{step-12:g}" height="{h}" fill="{t["accent"]}"/>'
                         f'<rect x="{x+4:g}" y="{Y1-8-h:g}" width="{step-12:g}" height="4" fill="{t["ink"]}"/>')
    elif s == "rounded":
        for i, c in enumerate(counts):
            h = (Y1 - Y0) * c / peak
            col = t["accent"] if i % 2 else t["accent2"]
            g.append(f'<rect x="{px(i)-step*0.3:g}" y="{Y1-max(h,6):g}" width="{step*0.6:g}" height="{max(h,6):g}" rx="{step*0.3:g}" fill="{col if c else t["grid"]}"/>')
    g.append("</g>")
    o += g
    for i in (0, 15, 30):  # date ticks
        d = dt.date.fromisoformat(days[i][0]).strftime("%d %b").upper()
        o.append(label(t, d if t["font"] == "pixel" else d.title(), px(i), H - 22, 14 if t["font"] == "pixel" else 12, t["mid"], anchor="middle"))
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    days = demo() if "--demo" in sys.argv else fetch(os.environ["GITHUB_TOKEN"])
    assert len(days) == 31, len(days)
    import xml.dom.minidom
    for name in THEMES:
        p = os.path.join(out, f"activity-{name}.svg")
        open(p, "w").write(render(name, days))
        xml.dom.minidom.parse(p)  # self-check: well-formed
    print("activity ok:", len(THEMES), "graphs,", sum(c for _, c in days), "contributions")
