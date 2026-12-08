"""Build design 01-pokedex: every SVG slice of the device + README.md.

Run:  python3 pokemon/01-pokedex/assets/build.py

How the "one continuous device" works on GitHub:
every row of the README is a line of <img align="top"> pieces whose widths are percentages of an
880-unit-wide device and whose heights are equal in that 880-unit space. align="top" removes the
baseline gap, so rows stack with no seams at any page width. Widgets sit between bezel slices whose
aspect ratio is computed from the widget's own size (WIDGETS below). If a widget host changes its
card size, update the numbers there and rebuild.
"""
import os, sys, textwrap
from xml.sax.saxutils import escape
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_tools"))
from pixelfont import pixel_text as PT, text_width as TW  # noqa: E402

# ---------------------------------------------------------------- palette
RED, RED_D, RED_L = "#DC0A2D", "#8E0B1F", "#F0506A"
CREAM, BLACK, WHITE, BEZ = "#F4ECD8", "#1A1A1A", "#FFFFFF", "#232323"
G1, G2, G3, G4 = "#9BBC0F", "#8BAC0F", "#306230", "#0F380F"
LENS = ("#BDEBFF", "#3D9BE9", "#1A5FA8", "#0C3F78")

W = 880                      # device width in SVG units
BZ0, BZ1 = 24, 856           # bezel outer edges
S0, S1 = 36, 844             # LCD screen edges (808 wide)
SW = S1 - S0

ANIM = ("@media (prefers-reduced-motion: reduce){*{animation:none!important}}")

# ---------------------------------------------------------------- facts / copy
NAME, USER = "Anurag Bhowmick", "the-wilful-youth"
PARTY = [  # (nickname, species, dex no, techs)
    ("LANGUAGES", "UNOWN", 201, ["Python", "Java", "C", "C++", "JavaScript", "TypeScript", "C#"]),
    ("WEB & BACKEND", "SPINARAK", 167, ["React", "Node.js", "Express", "Flask", "HTML", "CSS"]),
    ("DATA & AI", "PORYGON2", 233, ["TensorFlow", "PyTorch", "LangChain", "Keras", "MediaPipe", "FAISS", "scikit-learn"]),
    ("DATABASES", "SHUCKLE", 213, ["MongoDB", "MySQL", "SQLite"]),
    ("CLOUD & TOOLS", "MAGNEMITE", 81, ["Google Cloud", "Azure", "Heroku", "GitHub", "GitHub Actions", "Figma"]),
    ("CREATIVE", "SMEARGLE", 235, ["Photoshop", "After Effects", "Premiere Pro", "Audition", "Canva"]),
]
SPRITE = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/versions/generation-ii/crystal/{}.png"
SOCIALS = [
    ("LINKEDIN", "LinkedIn", "https://www.linkedin.com/in/anuragbhowmick/"),
    ("GITHUB", "GitHub", "https://github.com/the-wilful-youth"),
    ("GMAIL", "Gmail", "mailto:anuragbhowmick1711@gmail.com"),
    ("INSTAGRAM", "Instagram", "https://www.instagram.com/the_wilful_youth/"),
    ("DISCORD", "Discord", "https://discord.gg/ajqnqjPf"),
]
MENU = [("ENTRY", "dex-entry"), ("PARTY", "party"), ("BADGES", "badges"),
        ("SAVE", "save-data"), ("LOG", "encounters"), ("LINK", "link")]
FLAVOUR = ("It explores artificial intelligence, machine learning, modern systems and full stack "
           "development. It builds things that make people go 'wait, how did you do that?' "
           "and uses whatever gets the job done.")
MOTTO = "LEARN → BUILD → SHIP → IMPROVE → REPEAT"

# ---------------------------------------------------------------- widgets (url, native w, native h)
GBQ = "bg_color=9bbc0f&title_color=0f380f&text_color=0f380f&icon_color=306230&ring_color=0f380f&border_color=9bbc0f&border_radius=0&disable_animations=true"
WIDGETS = {
    "stats": ("https://github-stats-extended.vercel.app/api?username=the-wilful-youth&disable_animations=true&show_icons=true"
              "&include_all_commits=true&count_private=true&hide=stars&custom_title=Trainer%20Record&" + GBQ, 467, 170),
    "langs": ("https://github-stats-extended.vercel.app/api/top-langs/?username=the-wilful-youth&disable_animations=true&layout=compact"
              "&langs_count=8&custom_title=Moves%20Used%20Most&" + GBQ, 300, 190),
    "streak": ("https://streak-stats.demolab.com?user=the-wilful-youth&card_width=808&border=9BBC0F&border_radius=0&disable_animations=true"
               "&background=9BBC0F&stroke=0F380F&ring=306230&fire=0F380F&currStreakNum=0F380F&sideNums=0F380F"
               "&currStreakLabel=0F380F&sideLabels=0F380F&dates=306230", 808, 195),
    "trophy": ("https://github-profile-trophy-kappa.vercel.app/?username=the-wilful-youth&theme=dark_lover"
               "&column=6&row=1&no-frame=true&margin-w=0", 660, 110),
    "activity": ("https://raw.githubusercontent.com/the-wilful-youth/the-wilful-youth/output/pokemon/activity-01-pokedex.svg", 840, 250),
    "snake": ("https://raw.githubusercontent.com/the-wilful-youth/the-wilful-youth/output/pokemon/snake-01-pokedex", 880, 192),
}
FELT = "#0D0D0D"  # dark_lover trophy card background

# ---------------------------------------------------------------- svg helpers
def svg(name, x0, x1, h, body, style="", label=None):
    """Write the full-width drawing `body`, cropped to x0..x1 via viewBox."""
    w = x1 - x0
    st = f"<style>{style}{ANIM}</style>" if style else ""
    aria = f' role="img" aria-label="{escape(label, {chr(34): "&quot;"})}"' if label else ' aria-hidden="true"'
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="{x0:g} 0 {w:g} {h:g}"'
         f'{aria}>{st}{body}</svg>')
    with open(os.path.join(HERE, name), "w") as f:
        f.write(s)
    return name


def R(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{extra}/>'


def body(y, h):
    """Cross-section of the red device body (outline, highlight, right-side shade)."""
    return (R(0, y, W, h, BLACK) + R(3, y, W - 6, h, RED) + R(3, y, 5, h, RED_L) + R(W - 17, y, 14, h, RED_D))


def bezel_sides(y, h):
    return (R(BZ0, y, S0 - BZ0, h, BEZ) + R(S1, y, BZ1 - S1, h, BEZ) +
            R(S0 - 2, y, 2, h, "#0B0B0B") + R(S1, y, 2, h, "#0B0B0B"))


def lcd(y, h, fill=G1):
    return body(y, h) + bezel_sides(y, h) + R(S0, y, SW, h, fill)


def box(x, y, w, h, fill=G1, ink=G4):
    """Game Boy dialogue box: thick border + thin inner rule."""
    return (f'<rect x="{x+1.5:g}" y="{y+1.5:g}" width="{w-3:g}" height="{h-3:g}" rx="5" fill="{fill}" stroke="{ink}" stroke-width="3"/>'
            f'<rect x="{x+7:g}" y="{y+7:g}" width="{w-14:g}" height="{h-14:g}" rx="2" fill="none" stroke="{ink}" stroke-width="1.5"/>')


def chip(x, y, text, fill=G4, ink=G1, scale=2, pad=8):
    w = TW(text, scale) + 2 * pad
    h = 7 * scale + 10
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h/2:g}" fill="{fill}"/>'
            + PT(text, x + pad, y + 5, scale, ink)), w


def wrap_px(text, width, scale=2):
    per = int((width + scale) // (6 * scale))
    return textwrap.wrap(text.upper(), per)


def wrap_items(items, width, scale=2):
    """Wrap a ' • '-joined list without ever starting a line with a bullet."""
    lines, cur = [], ""
    for k, it in enumerate(items):
        nxt = (cur + " • " + it) if cur else it
        tail = "" if k == len(items) - 1 else " •"
        if cur and TW((nxt + tail).upper(), scale) > width:
            lines.append(cur + " •"); cur = it
        else:
            cur = nxt
    return [l.upper() for l in lines + [cur]]


def pct(units):
    # truncate (never round up) so a row can never exceed 100% and wrap
    return f"{int(units / W * 100 * 10000) / 10000:.4f}%"


# ---------------------------------------------------------------- README row builder
rows = []


def img(src, w, alt="", href=None, dark=None):
    t = f'<img src="{src}" width="{pct(w)}" align="top" alt="{alt}">'
    if dark:  # light/dark pair
        t = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}">'
             f'<source media="(prefers-color-scheme: light)" srcset="{src}">{t}</picture>')
    return f'<a href="{href}">{t}</a>' if href else t


def row(*pieces, anchor=None, _f=True):
    rows.append((f'<a name="{anchor}"></a>' if anchor else "") + "".join(pieces) + "<br>")


pending = []   # consecutive full-width strips, merged into one image so no row is shorter than MIN_ROW
pending_anchor = []
MIN_ROW = 60   # ~24px at phone width: shorter rows would expose the line-box strut as a gap


def full(name, h, drawing, style="", label=None, alt="", anchor=None):
    if anchor:
        flush()
        pending_anchor.append(anchor)
    pending.append((name, h, drawing, style, label, alt))


def flush():
    if not pending:
        return
    y, parts, styles, labels, alts = 0, [], [], [], []
    for _, h, d, st, lab, alt in pending:
        parts.append(f'<g transform="translate(0 {y:g})">{d}</g>')
        y += h
        if st and st not in styles: styles.append(st)
        if lab: labels.append(lab)
        if alt: alts.append(alt)
    assert y >= MIN_ROW, (pending[0][0], y)
    name = pending[0][0]
    anchor = pending_anchor.pop() if pending_anchor else None
    pending.clear()
    row(img("assets/" + svg(name, 0, W, y, "".join(parts), "".join(styles), " · ".join(labels) or None),
            W, " · ".join(alts)), anchor=anchor)


def framed(prefix, h, widgets, gap_fill=BEZ, felt=None):
    pic = any(wd[3] for wd in widgets)  # a <picture> row: wrap every piece the same way so rounding matches
    """A row of widgets inside the bezel. widgets = [(src, width_units, alt, dark_src)]."""
    d = lcd(0, h) if not felt else body(0, h) + bezel_sides(0, h) + R(S0, 0, SW, h, felt)
    x, xs = S0, []
    for i, (_, wu, _, _) in enumerate(widgets):
        xs.append((x, x + wu)); x += wu
    flush()
    out = [img("assets/" + svg(f"{prefix}-l.svg", 0, xs[0][0], h, d), xs[0][0])]
    for i, ((src, wu, alt, dark), (a, b)) in enumerate(zip(widgets, xs)):
        out.append(img(src, wu, alt, dark=dark))
        if i + 1 < len(widgets):
            nxt = xs[i + 1][0]
            if nxt > b:
                gd = d + R(b, 0, nxt - b, h, gap_fill)
                out.append(img("assets/" + svg(f"{prefix}-g{i}.svg", b, nxt, h, gd), nxt - b))
    out.append(img("assets/" + svg(f"{prefix}-r.svg", xs[-1][1], W, h, d), W - xs[-1][1]))
    if pic:
        out = [o if o.startswith("<picture") else f"<picture>{o}</picture>" for o in out]
    row(*out)


def bezel_top(name, label, page, anchor=None):
    h = 44
    d = body(0, h)
    d += f'<path d="M{BZ0} {h}V24Q{BZ0} 14 {BZ0+10} 14H{BZ1-10}Q{BZ1} 14 {BZ1} 24V{h}Z" fill="{BEZ}"/>'
    d += R(S0 - 2, h - 2, SW + 4, 2, "#0B0B0B")
    d += PT(label, S0 + 4, 22, 2, CREAM)
    for cx in (W / 2 - 10, W / 2 + 10):  # the two tiny red lamps on a real Pokédex screen bezel
        d += f'<circle cx="{cx:g}" cy="29" r="4" fill="{RED}" stroke="#000" stroke-width="1.5"/>'
    d += PT(page, S1 - 4, 22, 2, "#8A8A8A", anchor="end")
    full(name, h, d, alt="", anchor=anchor)


def bezel_bottom(name, caption=None):
    h = 60
    d = body(0, h)
    d += f'<path d="M{BZ0} 0H{BZ1}V18Q{BZ1} 28 {BZ1-10} 28H{BZ0+24}L{BZ0} 6Z" fill="{BEZ}"/>'
    d += R(S0 - 2, 0, SW + 4, 2, "#0B0B0B")
    d += f'<circle cx="{BZ0+46}" cy="14" r="6" fill="{RED}" stroke="#000" stroke-width="2"/>'
    for i in range(4):  # speaker slots
        d += R(BZ1 - 90 + i * 16, 9, 10, 3, "#0B0B0B") + R(BZ1 - 90 + i * 16, 15, 10, 3, "#0B0B0B")
    full(name, h, d)


# ================================================================= 1. DEVICE TOP
def device_top():
    h = 214
    outline = f"M1.5 {h+4}V30Q1.5 1.5 30 1.5H362L414 47.5H850Q878.5 47.5 878.5 76V{h+4}"
    d = (f'<defs><clipPath id="c"><path d="{outline}Z"/></clipPath>'
         f'<radialGradient id="l" cx=".35" cy=".32" r=".75"><stop offset="0" stop-color="{LENS[0]}"/>'
         f'<stop offset=".35" stop-color="{LENS[1]}"/><stop offset=".8" stop-color="{LENS[2]}"/>'
         f'<stop offset="1" stop-color="{LENS[3]}"/></radialGradient></defs>')
    d += f'<path d="{outline}Z" fill="{RED}"/>'
    d += f'<g clip-path="url(#c)">{R(3, 0, 5, h, RED_L)}{R(W-17, 0, 14, h, RED_D)}'
    # hinge seam: the raised lens plate on the left steps down to the right
    seam = "M0 188H372L422 152H880"
    d += f'<path d="{seam}" transform="translate(0 3)" fill="none" stroke="{RED_L}" stroke-width="2"/>'
    d += f'<path d="{seam}" fill="none" stroke="{BLACK}" stroke-width="3"/></g>'
    d += f'<path d="{outline}" fill="none" stroke="{BLACK}" stroke-width="3"/>'
    # big lens
    cx, cy = 92, 96
    d += f'<circle cx="{cx}" cy="{cy}" r="62" fill="{WHITE}" stroke="{BLACK}" stroke-width="3"/>'
    d += f'<circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="#D8D2C4" stroke-width="6" stroke-dasharray="0 0" transform="translate(2 3)" opacity=".0"/>'
    d += f'<circle cx="{cx}" cy="{cy}" r="48" fill="url(#l)" stroke="{BLACK}" stroke-width="3"/>'
    d += f'<ellipse class="gl" cx="{cx-16}" cy="{cy-18}" rx="15" ry="9" fill="{WHITE}" opacity=".85" transform="rotate(-30 {cx-16} {cy-18})"/>'
    d += f'<circle cx="{cx+20}" cy="{cy+20}" r="4" fill="{WHITE}" opacity=".35"/>'
    # three LEDs
    for i, (c, hi) in enumerate([("#E5132E", "#FF8A96"), ("#F2C230", "#FFF0A8"), ("#3FB34A", "#B9F0A0")]):
        x = 186 + i * 36
        d += (f'<g class="led led{i}"><circle cx="{x}" cy="38" r="12" fill="{c}" stroke="{BLACK}" stroke-width="3"/>'
              f'<circle cx="{x-4}" cy="34" r="3.5" fill="{hi}"/></g>')
    # engraved device label under the LEDs
    for dy, c in ((2, RED_L), (0, RED_D)):  # embossed: highlight then ink
        d += PT("POKéDEX", 176, 104 + dy, 3, c) + PT("TRAINER EDITION", 177, 134 + dy, 2, c)
    # name plate on the lower-right plate
    px, py, pw, ph = 438, 62, 418, 80
    d += f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="{RED_D}" stroke="{BLACK}" stroke-width="2.5"/>'
    d += R(px + 3, py + 3, pw - 6, 3, "#6A0715")
    d += PT(NAME.upper(), px + pw / 2, py + 16, 4, CREAM, anchor="middle")
    d += PT("@" + USER.upper(), px + pw / 2, py + 54, 2, "#F7B9C2", anchor="middle")
    d += PT("STUDENT • BUILDER • EXPLORER", W / 2 + 216, 166, 2, CREAM, anchor="middle")
    style = (".led{animation:b 3s steps(1) infinite}.led1{animation-delay:.4s}.led2{animation-delay:.8s}"
             "@keyframes b{0%,100%{opacity:1}6%{opacity:.35}}"
             ".gl{animation:g 4s ease-in-out infinite}@keyframes g{0%,100%{opacity:.85}50%{opacity:.45}}")
    full("top.svg", h, d, style, label=f"Pokédex device top: {NAME}, @{USER}, Student • Builder • Explorer",
         alt=f"Pokédex device header — {NAME} (@{USER}) — Student • Builder • Explorer")


# ================================================================= 2. MENU KEYS
def menu():
    h = 64
    d = body(0, h)
    n, x0, span = len(MENU), BZ0, BZ1 - BZ0
    step = span / n
    edges = [0] + [x0 + step * i for i in range(1, n)] + [W]
    for i, (lab, _) in enumerate(MENU):
        kx, kw = x0 + step * i + 4, step - 8
        sel = i == 0
        face, ink, edge = (G1, G4, G3) if sel else ("#2E2E2E", CREAM, "#0B0B0B")
        d += f'<rect x="{kx:g}" y="13" width="{kw:g}" height="38" rx="6" fill="{edge}" stroke="{BLACK}" stroke-width="2"/>'
        d += f'<rect x="{kx+2:g}" y="14" width="{kw-4:g}" height="31" rx="5" fill="{face}"/>'
        text = ("▶" if sel else "") + lab
        tx = kx + kw / 2 + (0 if not sel else 0)
        if sel:
            tw = TW(text, 2)
            d += PT("▶", tx - tw / 2, 23, 2, ink, extra='class="cur"')
            d += PT(lab, tx - tw / 2 + 12, 23, 2, ink)
        else:
            d += PT(lab, tx, 23, 2, ink, anchor="middle")
    style = ".cur{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}"
    flush()
    pieces = []
    for i, (lab, anc) in enumerate(MENU):
        a, b = edges[i], edges[i + 1]
        pieces.append(img("assets/" + svg(f"menu-{lab.lower()}.svg", a, b, h, d, style, label=f"Menu: {lab}"),
                          b - a, alt=f"{lab}", href=f"#{anc}"))
    row(*pieces)


# ================================================================= 3. TRAINER CARD
def trainer_card():
    bezel_top("card-top.svg", "TRAINER CARD", "01/06", anchor="trainer-card")
    h = 214
    d = lcd(0, h)
    d += box(S0 + 14, 14, 476, h - 28)
    fields = [("NAME", NAME.upper()), ("ID", USER.upper()), ("CLASS", "CS STUDENT"),
              ("PRONOUNS", "HE/HIM"), ("STATUS", "ONLINE"), ("MODE", "STUDENT")]
    for i, (k, v) in enumerate(fields):
        y = 34 + i * 26
        d += PT(k, S0 + 34, y, 2, G3) + PT(v, S0 + 150, y, 2, G4)
    # blinking online dot next to STATUS
    d += f'<rect class="on" x="{S0+150+TW("ONLINE",2)+10}" y="{34+4*26+3}" width="8" height="8" fill="{G4}"/>'
    bx = S0 + 502
    d += box(bx, 14, S1 - 14 - bx, h - 28)
    d += PT("CURRENTLY", bx + 22, 34, 2, G3)
    for i, t in enumerate(["BUILDING THINGS", "LEARNING", "  CONTINUOUSLY", "TRYING NEW IDEAS"]):
        d += PT(("▶ " if not t.startswith(" ") else "") + t.strip() if not t.startswith(" ") else "  " + t.strip(),
                bx + 22, 58 + i * 22, 2, G4)
    d += PT("TOOLS: WHATEVER", bx + 22, 150, 2, G3)
    d += PT("GETS THE JOB DONE", bx + 22, 168, 2, G3)
    style = ".on{animation:k 1.6s steps(1) infinite}@keyframes k{50%{opacity:0}}"
    full("card.svg", h, d, style, label="Trainer card",
         alt=f"Trainer card — Name {NAME}, ID {USER}, class Computer Science Student, pronouns He/Him, status Online, "
             "currently building things, learning continuously, trying new ideas; tools: whatever gets the job done")
    bezel_bottom("card-bot.svg")


# ================================================================= 4. DEX ENTRY
LAPTOP = """
.....................
..KKKKKKKKKKKKKKKKK..
..KDDDDDDDDDDDDDDDK..
..KDLLLLLLLLLLLLLDK..
..KDLKKLLLLLLLLLLDK..
..KDLLKKLLLLLLLLLDK..
..KDLKKLLKKKKLLLLDK..
..KDLLLLLLLLLLLLLDK..
..KDLKKKKKKLLLLLLDK..
..KDLLLLLLLLLLLLLDK..
..KDLKKKKLLLLLLLLDK..
..KDLLLLLLLLLLLLLDK..
..KDDDDDDDDDDDDDDDK..
..KKKKKKKKKKKKKKKKK..
.KMMMMMMMMMMMMMMMMMK.
KMMDMDMDMDMDMDMDMDMMK
KMMMDMDMDMDMDMDMDMMMK
KMMMMMMMKKKKKMMMMMMMK
KKKKKKKKKKKKKKKKKKKKK
"""


def pixel_art(art, x, y, s, cmap):
    out = []
    for r, line in enumerate(art.strip("\n").splitlines()):
        for c, ch in enumerate(line):
            if ch in cmap:
                out.append(R(x + c * s, y + r * s, s, s, cmap[ch]))
    return "".join(out)


def dex_entry():
    bezel_top("entry-top.svg", "POKéDEX ENTRY", "02/06", anchor="dex-entry")
    h = 360
    d = lcd(0, h)
    # picture window
    wx, wy, ww = S0 + 20, 18, 184
    d += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{ww}" fill="{G2}" stroke="{G4}" stroke-width="3"/>'
    d += pixel_art(LAPTOP, wx + (ww - 21 * 7) / 2, wy + 26, 7, {"K": G4, "D": G3, "L": G1, "M": G2})
    d += f'<rect class="cur" x="{wx + (ww-147)/2 + 7*11}" y="{wy+26+7*10}" width="14" height="7" fill="{G4}"/>'
    d += PT("№001", wx + ww / 2, wy + ww + 12, 3, G4, anchor="middle")
    # name + species
    tx = S0 + 232
    d += PT("ANURAG", tx, 22, 5, G4)
    d += PT("THE BUILDER POKéMON", tx, 70, 2, G3)
    d += R(tx, 92, S1 - 20 - tx, 3, G4)
    # types (= interests)
    d += PT("TYPE", tx, 110, 2, G3)
    cx = tx + 62
    for t in ["AI", "ML", "SYSTEMS", "FULL-STACK", "DESIGN"]:
        c, w = chip(cx, 105, t)
        d += c
        cx += w + 6
    rows_ = [("HABITAT", "ONLINE"), ("LEARNS BY", "BUILDING"), ("MIND", "AI + SYSTEMS + DESIGN"),
             ("TURNS", "IDEAS INTO INTERFACES")]
    for i, (k, v) in enumerate(rows_):
        y = 144 + i * 22
        d += PT(k, tx, y, 2, G3) + PT(v, tx + 136, y, 2, G4)
    # flavour text box
    by = 240
    d += box(S0 + 14, by, SW - 28, h - by - 12)
    for i, line in enumerate(wrap_px(FLAVOUR, SW - 80)):
        d += PT(line, S0 + 34, by + 20 + i * 20, 2, G4)
    d += f'<path class="cur" d="M{S1-48} {h-34}h14l-7 8z" fill="{G4}"/>'
    style = ".cur{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}"
    full("entry.svg", h, d, style, label="Pokédex entry",
         alt="Pokédex entry №001 — ANURAG, The Builder Pokémon. Type: AI, ML, Systems, Full-stack, Design. "
             "Habitat: online. Learns by building. " + FLAVOUR)
    # motto strip
    h2 = 62
    d = lcd(0, h2)
    d += box(S0 + 14, 0, SW - 28, h2 - 12, fill=G4, ink=G4)
    d += PT("MOTTO", S0 + 34, 18, 2, G2)
    d += PT(MOTTO, S0 + 34 + 84, 18, 2, G1)
    full("motto.svg", h2, d, label="Motto", alt="Motto: learn → build → ship → improve → repeat")
    bezel_bottom("entry-bot.svg")


# ================================================================= 5. PARTY
def party():
    bezel_top("party-top.svg", "POKéMON PARTY", "03/06", anchor="party")
    total = sum(len(p[3]) for p in PARTY)
    h = 44
    d = lcd(0, h)
    d += PT("CHOOSE A POKéMON.", S0 + 22, 18, 2, G4)
    d += PT(f"{len(PARTY)} SLOTS • {total} TECHS", S1 - 22, 18, 2, G3, anchor="end")
    full("party-head.svg", h, d, alt=f"Party: {len(PARTY)} slots, {total} technologies")

    SPR = 76                       # sprite window = height of the techs row
    WX0 = S0 + 22
    WX1 = WX0 + SPR
    C0, C1 = S0 + 10, S1 - 10      # slot card edges
    HH = 50                        # slot header height (card top .. window top)

    def card_close(d, y):          # bottom of a slot card, y = top of strip
        d += R(WX0 - 3, y, SPR + 6, 3, G4)
        d += (f'<path d="M{C0+1.5} {y}V{y+8}Q{C0+1.5} {y+13.5} {C0+7} {y+13.5}H{C1-7}Q{C1-1.5} {y+13.5} {C1-1.5} {y+8}V{y}" '
              f'fill="{G2}" stroke="{G4}" stroke-width="3"/>')
        return d

    for i, (nick, species, dex, techs) in enumerate(PARTY):
        n = len(techs)
        # header strip: (close previous card) + open this card + nickname / level / decorative HP bar
        top = 18 if i else 0
        hh = top + HH
        d = lcd(0, hh)
        if i:
            d = card_close(d, 0)
        y = top + 6
        d += (f'<path d="M{C0+1.5} {hh}V{y+7}Q{C0+1.5} {y+1.5} {C0+7} {y+1.5}H{C1-7}Q{C1-1.5} {y+1.5} {C1-1.5} {y+7}V{hh}" '
              f'fill="{G2}" stroke="{G4}" stroke-width="3"/>')
        d += R(WX0 - 3, hh - 3, SPR + 6, 3, G4)
        d += PT(f"{i+1}", WX0 + SPR / 2, y + 16, 3, G3, anchor="middle")
        tx = WX1 + 18
        d += PT(nick, tx, y + 16, 3, G4)
        d += PT("/" + species, tx + TW(nick, 3) + 10, y + 23, 2, G3)
        hx = S1 - 244
        d += PT(f":L{n}", hx - 70, y + 23, 2, G4)
        d += PT("HP", hx, y + 23, 2, G4)
        bx, bw = hx + 30, 140
        d += f'<rect x="{bx}" y="{y+21}" width="{bw}" height="11" rx="5.5" fill="{G4}"/>'
        d += f'<rect x="{bx+3}" y="{y+24}" width="{bw-6}" height="5" rx="2.5" fill="{G3}"/>'
        d += PT(f"{n}/{n}", S1 - 24, y + 23, 2, G4, anchor="end")
        full(f"party-h{i+1}.svg", hh, d, label=f"Slot {i+1}: {nick}, {species}, level {n}, HP {n}/{n}")
        # techs row: [L | sprite | R]
        d = lcd(0, SPR)
        d += R(C0, 0, C1 - C0, SPR, G2) + R(C0, 0, 3, SPR, G4) + R(C1 - 3, 0, 3, SPR, G4)
        d += R(WX0 - 3, 0, 3, SPR, G4) + R(WX1, 0, 3, SPR, G4)
        lines = wrap_items(techs, C1 - 20 - tx)
        assert len(lines) <= 2, (nick, lines)
        y0 = 22 if len(lines) == 1 else 12
        for j, line in enumerate(lines):
            d += PT(line, tx, y0 + j * 24, 2, G4)
        mid = f"party-{i+1}"
        L = svg(f"{mid}-l.svg", 0, WX0, SPR, d)
        Rr = svg(f"{mid}-r.svg", WX1, W, SPR, d, label=f"{nick}: {', '.join(techs)}")
        flush()
        row(img("assets/" + L, WX0),
            img(SPRITE.format(dex), SPR, alt=f"{species.title()} sprite"),
            img("assets/" + Rr, W - WX1, alt=f"Party slot {i+1}, {nick.title()} (Lv {n}, HP {n}/{n} = techs in slot): {', '.join(techs)}"))
    h = 52
    d = card_close(lcd(0, h), 0)
    d += PT("LV AND HP = TECHS IN THE SLOT. DECORATIVE, NOT A SKILL SCORE.", W / 2, 28, 2, G3, anchor="middle")
    full("party-foot.svg", h, d, alt="Level and HP show the number of technologies in the slot; decorative, not a skill score")
    bezel_bottom("party-bot.svg")


# ================================================================= 6. BADGE CASE
def badges():
    bezel_top("badge-top.svg", "BADGE CASE", "04/06", anchor="badges")
    src, tw, th = WIDGETS["trophy"]
    def felt(y, h, top=False, bottom=False):
        d = body(y, h) + bezel_sides(y, h) + R(S0, y, SW, h, FELT)
        return d
    # stitched border: drawn on top/bottom strips + vertical stitches in side felt
    st = f'stroke="{CREAM}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="6 5" fill="none"'
    h1 = 46
    d = felt(0, h1) + f'<path d="M{S0+14} {h1}V14H{S1-14}V{h1}" {st}/>'
    d += PT("TROPHIES EARNED ON GITHUB", W / 2, 22, 2, CREAM, anchor="middle")
    full("badge-a.svg", h1, d)
    pad = (SW - tw) / 2
    hh = th
    d = felt(0, hh) + f'<path d="M{S0+14} 0V{hh}M{S1-14} 0V{hh}" {st}/>'
    L = svg("badge-l.svg", 0, S0 + pad, hh, d)
    Rr = svg("badge-r.svg", S1 - pad, W, hh, d)
    flush()
    row(img("assets/" + L, S0 + pad), img(src, tw, alt="GitHub trophies (gym badges)"), img("assets/" + Rr, W - S1 + pad))
    h2 = 22
    d = felt(0, h2) + f'<path d="M{S0+14} 0V{h2-8}H{S1-14}V0" {st}/>'
    full("badge-b.svg", h2, d)
    bezel_bottom("badge-bot.svg")


# ================================================================= 7. SAVE DATA
def save_data():
    bezel_top("save-top.svg", "SAVE DATA", "05/06", anchor="save-data")
    h = 150
    d = lcd(0, h)
    bw = 420
    d += box(S0 + 14, 14, bw, h - 28)
    total = sum(len(p[3]) for p in PARTY)
    for i, (k, v) in enumerate([("PLAYER", "ANURAG"), ("BADGES", "SEE CASE ▲"),
                                ("POKéDEX", f"{total} TECHS CAUGHT"), ("TIME", "STILL PLAYING")]):
        y = 34 + i * 23
        d += PT(k, S0 + 34, y, 2, G3) + PT(v, S0 + 150, y, 2, G4)
    qx = S0 + 14 + bw + 14
    d += box(qx, 14, S1 - 14 - qx, h - 28)
    d += PT("WOULD YOU LIKE TO", qx + 22, 34, 2, G4)
    d += PT("SAVE THE GAME?", qx + 22, 54, 2, G4)
    d += PT("YES", qx + 46, 88, 2, G4) + PT("NO", qx + 132, 88, 2, G4)
    d += PT("▶", qx + 28, 88, 2, G4, extra='class="cur"')
    d += PT("STATS BELOW ARE LIVE.", qx + 22, 112, 1.5, G3) if False else ""
    style = ".cur{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}"
    full("save-head.svg", h, d, style, label="Save data",
         alt=f"Save screen — Player ANURAG, Badges: see badge case, Pokédex: {total} techs caught, Time: still playing")
    # stats + langs share one row: widths chosen so their rendered heights match
    s, sw, sh = WIDGETS["stats"]; l, lw, lh = WIDGETS["langs"]
    gap = 8
    T = SW - gap
    a1, a2 = sh / sw, lh / lw
    w1 = T * a2 / (a1 + a2); w2 = T - w1
    hrow = w1 * a1
    dv = lambda nm: full(nm, 8, lcd(0, 8) + R(S0, 0, SW, 8, BEZ))
    dv("save-d0.svg")
    framed("save-a", hrow, [(s, w1, "GitHub stats: commits, PRs, issues, contributions and rank", None),
                            (l, w2, "Most used languages", None)])
    k, kw, kh = WIDGETS["streak"]
    framed("save-b", SW * kh / kw, [(k, SW, "GitHub contribution streak", None)])
    h = 34
    d = lcd(0, h) + PT("ANURAG SAVED THE GAME. WIDGETS REFRESH LIVE.", S0 + 22, 12, 2, G3)
    full("save-foot.svg", h, d, alt="")
    bezel_bottom("save-bot.svg")


# ================================================================= 8. ENCOUNTERS
def encounters():
    bezel_top("enc-top.svg", "WILD AREA", "06/06", anchor="encounters")
    a, aw, ah = WIDGETS["activity"]
    h = 30
    full("enc-head.svg", h, lcd(0, h) + PT("TALL GRASS AHEAD. WILD COMMITS LIVE HERE.", S0 + 14, 9, 2, G4), alt="")
    framed("enc-a", SW * ah / aw, [(a, SW, "Encounter log: contributions in the last 31 days", None)])
    h = 62
    d = lcd(0, h) + R(S0, 0, SW, 8, BEZ) + R(S0, h - 8, SW, 8, BEZ)
    d += box(S0, 8, SW, h - 16, fill=CREAM, ink=BLACK)
    d += PT("A WILD EKANS APPEARED! IT IS EATING THE CONTRIBUTION GRAPH.", S0 + 22, 25, 2, BLACK)
    full("enc-msg.svg", h, d, label="A wild Ekans appeared", alt="A wild Ekans appeared! It is eating the contribution graph.")
    n, nw, nh = WIDGETS["snake"]
    framed("enc-b", SW * nh / nw, [(n + "-light.svg", SW, "Ekans-coloured snake eating the contribution graph", n + "-dark.svg")])
    bezel_bottom("enc-bot.svg")


# ================================================================= 9. DEVICE BOTTOM (controls + socials)
def controls():
    h = 150
    d = body(0, h)
    # D-pad
    cx, cy = 86, 70
    arm, th = 34, 30
    dp = (f"M{cx-th/2} {cy-arm-th/2}h{th}v{arm}h{arm}v{th}h-{arm}v{arm}h-{th}v-{arm}h-{arm}v-{th}h{arm}z")
    d += f'<path d="{dp}" transform="translate(3 4)" fill="{RED_D}"/>'
    d += f'<path d="{dp}" fill="#2A2A2A" stroke="{BLACK}" stroke-width="3" stroke-linejoin="round"/>'
    d += f'<circle cx="{cx}" cy="{cy}" r="9" fill="#1E1E1E"/>'
    for ang in (0, 90, 180, 270):
        d += f'<path d="M{cx} {cy-arm-th/2+8}l-6 8h12z" fill="#555" transform="rotate({ang} {cx} {cy})"/>'
    # A / B
    for lab, bx, by in (("B", W - 120, 84), ("A", W - 62, 58)):
        d += f'<circle cx="{bx+3}" cy="{by+4}" r="22" fill="{RED_D}"/>'
        d += f'<circle cx="{bx}" cy="{by}" r="22" fill="#2A2A2A" stroke="{BLACK}" stroke-width="3"/>'
        d += f'<circle cx="{bx-7}" cy="{by-8}" r="5" fill="#4A4A4A"/>'
        d += PT(lab, bx, by + 28, 2, CREAM, anchor="middle")
    # socials as START/SELECT-style buttons
    x0, x1 = 150, W - 166
    step = (x1 - x0) / len(SOCIALS)
    edges = [0] + [x0 + step * i for i in range(1, len(SOCIALS))] + [W]
    for i, (lab, _, _) in enumerate(SOCIALS):
        mx = x0 + step * i + step / 2
        g = (f'<rect x="{mx-30}" y="{58}" width="60" height="18" rx="9" fill="{RED_D}" transform="rotate(-24 {mx} 67) translate(2 3)"/>'
             f'<rect x="{mx-30}" y="{58}" width="60" height="18" rx="9" fill="#2A2A2A" stroke="{BLACK}" stroke-width="2.5" transform="rotate(-24 {mx} 67)"/>')
        d += g + PT(lab, mx, 100, 2, CREAM, anchor="middle")
    d += PT("▶ LINK CABLE", W / 2, 22, 2, RED_D, anchor="middle")
    flush()
    pieces = []
    for i in range(len(SOCIALS) + 2):
        if i == 0:
            a, b = 0, x0
        elif i == len(SOCIALS) + 1:
            a, b = x1, W
        else:
            a, b = x0 + step * (i - 1), x0 + step * i
        if 0 < i <= len(SOCIALS):
            lab, nice, url = SOCIALS[i - 1]
            pieces.append(img("assets/" + svg(f"btn-{lab.lower()}.svg", a, b, h, d, label=nice), b - a,
                              alt=f"{nice}", href=url))
        else:
            pieces.append(img("assets/" + svg(f"ctl-{'l' if i == 0 else 'r'}.svg", a, b, h, d), b - a))
    row(*pieces, anchor="link")
    # bottom cap
    h = 70
    path = f"M1.5 -4V{h-30}Q1.5 {h-1.5} 30 {h-1.5}H850Q878.5 {h-1.5} 878.5 {h-30}V-4"
    d = f'<defs><clipPath id="c"><path d="{path}Z"/></clipPath></defs><path d="{path}Z" fill="{RED}"/>'
    d += f'<g clip-path="url(#c)">{R(3, -4, 5, h + 4, RED_L)}{R(W-17, -4, 14, h + 4, RED_D)}</g>'
    d += f'<path d="{path}" fill="none" stroke="{BLACK}" stroke-width="3"/>'
    for i in range(6):
        x = W - 70 - i * 18
        d += f'<rect x="{x}" y="14" width="6" height="34" rx="3" fill="{RED_D}" transform="rotate(30 {x} 31)"/>'
    d += PT(f"DEX/{USER.upper()}", 40, 26, 2, RED_D)
    full("bottom.svg", h, d)
    flush()


# ================================================================= README
def build():
    for f in os.listdir(HERE):
        if f.endswith(".svg"):
            os.remove(os.path.join(HERE, f))
    device_top(); flush(); menu(); trainer_card(); dex_entry(); party(); badges(); save_data(); encounters(); controls()
    device = "\n".join(rows)
    techs = "\n".join(f"| {p[0].title().replace('&', '&amp;')} | {p[1].title()} | {', '.join(p[3])} |" for p in PARTY)
    socials = " · ".join(f'<a href="{u}">{n}</a>' for _, n, u in SOCIALS)
    readme = f"""<div>
{device}
</div>

<p align="center">
  <img src="https://komarev.com/ghpvc/?username=the-wilful-youth&label=TRAINERS%20MET&color=306230&style=flat-square" alt="Profile visitor counter">
</p>

<details>
<summary><b>Pokédex text mode</b> (everything on the screens above, as plain text)</summary>

**{NAME}** · [@{USER}](https://github.com/{USER}) · Student • Builder • Explorer

**Trainer card** — Computer Science Student · He/Him · Online · currently building things, learning continuously, trying new ideas · tools: whatever gets the job done

**Dex entry №001 — The Builder Pokémon.** Type: AI, ML, Systems, Full-stack, Design. {FLAVOUR}

**Motto** — learn → build → ship → improve → repeat

**Party** (Lv and HP = number of technologies in the slot)

| Slot | Partner | Technologies |
|---|---|---|
{techs}

**Badge case, save data, wild area** — GitHub trophies, stats, top languages, streak, a 31-day contribution log and the contribution snake (live widgets).

**Link cable** — {socials}

</details>

<sub>Pokémon and sprites © Nintendo / Creatures / GAME FREAK / The Pokémon Company. Fan-made, non-commercial. Sprites via PokéAPI.</sub>
"""
    with open(os.path.join(HERE, "..", "README.md"), "w") as f:
        f.write(readme)
    big = [f for f in os.listdir(HERE) if f.endswith(".svg") and os.path.getsize(os.path.join(HERE, f)) > 150_000]
    assert not big, big
    print(len([f for f in os.listdir(HERE) if f.endswith('.svg')]), "svgs,", len(rows), "rows")


if __name__ == "__main__":
    build()
