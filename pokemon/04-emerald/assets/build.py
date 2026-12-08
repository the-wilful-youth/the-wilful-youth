"""Builds every custom SVG for design 04-emerald (Pokémon Emerald / GBA game session),
and syncs the README's alt texts, party sprites and text version, all from ../profile.toml.
Run: python3 pokemon/04-emerald/assets/build.py      (then: pokemon/use.sh 04-emerald)
Edit profile.toml, not this file, to change text. Only original UI is drawn: no Pokémon, no logo.
"""
import os, sys, base64, html, io
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_tools"))
import pixelfont
from pixelfont import pixel_text, text_width as TW
import re, itertools, tomllib
_ids = itertools.count()

pixelfont._G.update({  # extra GBA glyphs, added locally so _tools stays untouched
    "◀": "00010 00110 01110 11110 01110 00110 00010",
    "▼": "00000 11111 11111 01110 01110 00100 00000",
    "●": "00000 01110 11111 11111 11111 01110 00000",
    "×": "00000 10001 01010 00100 01010 10001 00000",
})


# ---------------------------------------------------------------- profile.toml (the only file people edit)
class ProfileError(Exception):
    pass


def fit(text, max_chars, where):
    """Validate one profile string: non-empty, drawable in the pixel font, fits its box. Returns it as typed."""
    if not isinstance(text, str) or not text.strip():
        raise ProfileError(f"{where}: must be some text in quotes")
    shown = text.upper().replace("·", "•")
    bad = sorted({c for c in shown if c not in pixelfont._G})
    if bad:
        raise ProfileError(f"{where}: {' '.join(repr(c) for c in bad)} can't be drawn in the pixel font (in \"{text}\")")
    if len(shown) > max_chars:
        raise ProfileError(f"{where}: \"{text}\" is {len(shown)} characters, max is {max_chars}")
    return text


def load_profile(path=os.path.join(HERE, "..", "profile.toml")):
    try:
        with open(path, "rb") as f:
            c = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise ProfileError(f"profile.toml isn't valid (check quotes and commas): {e}")

    def sec(name):
        if name not in c:
            raise ProfileError(f"profile.toml is missing the [{name}] section")
        return c[name]

    def key(d, k, where):
        if k not in d:
            raise ProfileError(f"{where}: missing `{k} = ...`")
        return d[k]

    t, tr = sec("title"), sec("trainer")
    P = {
        "first": fit(key(t, "first_name", "[title]"), 13, "[title] first_name"),
        "last": fit(key(t, "last_name", "[title]"), 15, "[title] last_name"),
        "ribbon": fit(key(t, "ribbon", "[title]"), 30, "[title] ribbon"),
        "tagline": fit(key(t, "tagline", "[title]"), 50, "[title] tagline"),
        "username": fit(key(t, "username", "[title]"), 22, "[title] username"),
        "name": fit(key(tr, "name", "[trainer]"), 21, "[trainer] name"),
        "id": fit(key(tr, "id", "[trainer]"), 22, "[trainer] id"),
        "class": fit(key(tr, "class", "[trainer]"), 21, "[trainer] class"),
        "status": fit(key(tr, "status", "[trainer]"), 13, "[trainer] status"),
        "pronouns": fit(key(tr, "pronouns", "[trainer]"), 21, "[trainer] pronouns"),
        "mindset": fit(key(tr, "mindset", "[trainer]"), 46, "[trainer] mindset"),
        "monogram": fit(key(tr, "monogram", "[trainer]"), 2, "[trainer] monogram"),
        "photo": tr.get("photo", ""),
        "photo_style": tr.get("photo_style", "pixel"),
    }
    if P["photo_style"] not in ("pixel", "photo"):
        raise ProfileError('[trainer] photo_style must be "pixel" or "photo"')
    boxes = key(sec("intro"), "boxes", "[intro]")
    if not boxes:
        raise ProfileError("[intro] boxes: add at least one box")
    for i, box in enumerate(boxes, 1):
        if not isinstance(box, list) or not 1 <= len(box) <= 3:
            raise ProfileError(f"[intro] box {i}: needs 1 to 3 lines, like [\"line one\", \"line two\"]")
        for j, ln in enumerate(box, 1):
            fit(ln, 43, f"[intro] box {i}, line {j}")
    P["intro"] = boxes
    party = c.get("party", [])
    if len(party) != 6:
        raise ProfileError(f"[[party]]: needs exactly 6 Pokémon, found {len(party)}")
    P["party"] = []
    for i, p in enumerate(party, 1):
        w = f"[[party]] #{i}"
        dex = key(p, "dex", w)
        if not isinstance(dex, int) or not 1 <= dex <= 386:
            raise ProfileError(f"{w}: dex must be a number from 1 to 386 (Emerald sprites only go up to Deoxys)")
        P["party"].append((dex, fit(key(p, "species", w), 16, f"{w} species"),
                           fit(key(p, "interest", w), 16, f"{w} interest"), str(p.get("note", ""))))
    bag = c.get("bag", [])
    if len(bag) != 6:
        raise ProfileError(f"[[bag]]: needs exactly 6 pockets, found {len(bag)}")
    P["bag"] = []
    for i, b in enumerate(bag, 1):
        w = f"[[bag]] #{i}"
        items = key(b, "items", w)
        if not isinstance(items, list) or not 1 <= len(items) <= 7:
            raise ProfileError(f"{w}: items needs 1 to 7 entries")
        lim = 13 if i == 1 else 18  # pocket 1 prefixes "TM01 "
        P["bag"].append((fit(key(b, "pocket", w), 16, f"{w} pocket"), fit(key(b, "category", w), 18, f"{w} category"),
                         fit(key(b, "badge", w), 6, f"{w} badge"), [fit(it, lim, f"{w} item") for it in items]))
    return P


try:
    P = load_profile()
except ProfileError as e:
    sys.exit(f"profile.toml problem: {e}")
UP = lambda s: s.upper()  # pixel art is upper-case; README text keeps the typed casing
N_ITEMS = sum(len(b[3]) for b in P["bag"])
# One description per image: used as the SVG's own title AND as the README alt text, so they never drift.
ALT = {
    "title": f"Title screen: {P['first']} {P['last']}, {P['ribbon']}. {P['tagline']}. Press Start.",
    "intro": f"New game. A professor's dialogue boxes introduce {P['first']}: " + " ".join(" ".join(b) for b in P["intro"]),
    "trainer-card": (f"Trainer card. Name: {P['name']}. ID: {P['id']}. Class: {P['class']}. Status: {P['status']}. "
                     f"Pronouns: {P['pronouns']}. Mindset: {P['mindset']}. Badges: " + ", ".join(b[1] for b in P["bag"]) + "."),
    "bag": f"{P['first']}'s bag, six pockets, {N_ITEMS} items. " + " ".join(f"{b[0]} ({b[1]}): {', '.join(b[3])}." for b in P["bag"]),
    "save-top": f"Save screen. Player: {P['first']}. Status: {P['status']}. Party: 6. Bag: {N_ITEMS} items. Would you like to save the game? Yes.",
    "save-bottom": f"Saving. Don't turn off the power. {P['first']} saved the game.",
}
for _i, (_dex, _sp, _int, _note) in enumerate(P["party"], 1):
    ALT[f"party-{_i}"] = f"Slot {_i}, {_sp}: {_int}" + (f", {_note}" if _note else "")

# palette
INK, BLACK = "#283828", "#101010"
EM, EMD, EML, EMP = "#30A860", "#206838", "#70C888", "#B8E8B0"
TEAL, TEALD = "#58806A", "#3E6250"
CREAM, CREAM2, SHADOW = "#F8F0D8", "#E8E0C0", "#D8D0B0"
GREY, GREYD, WHITE = "#C0C0C0", "#8C8C94", "#FCFCF4"

CSS = """
.blink{animation:blink 1.1s steps(1) infinite}
.tw{animation:tw 2.4s steps(1) infinite}
.tw2{animation:tw 3.1s steps(1) .8s infinite}
.wave{animation:wave 2s steps(2) infinite}
.pulse{animation:pulse 1.6s steps(8) infinite}
@keyframes blink{0%{opacity:1}50%{opacity:0}}
@keyframes tw{0%{opacity:1}70%{opacity:.25}}
@keyframes wave{0%{transform:translateX(0)}100%{transform:translateX(8px)}}
@keyframes pulse{0%{transform:translateX(0)}100%{transform:translateX(256px)}}
@media (prefers-reduced-motion:reduce){.blink,.tw,.tw2,.wave,.pulse{animation:none}}
"""


def svg(name, w, h, body, label):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
         f'shape-rendering="crispEdges" role="img" aria-label="{label}"><title>{label}</title>'
         f'<style>{CSS}</style>{body}</svg>')
    with open(os.path.join(HERE, name), "w") as f:
        f.write(s)
    print(f"{name:28s} {len(s)/1024:6.1f} KB")


def R(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def cham(x, y, w, h, c, fill, extra=""):
    """Rectangle with 1-step pixel chamfered corners (c = corner cut)."""
    return (f'<path fill="{fill}"{extra} d="M{x+c} {y}h{w-2*c}v{c}h{c}v{h-2*c}h{-c}v{c}h{-(w-2*c)}'
            f'v{-c}h{-c}v{-(h-2*c)}h{c}z"/>')


def _d(text):
    return re.search(r'd="([^"]*)"', pixel_text(text.replace('·', '•'), 0, 0, scale=1)).group(1)


def _x(text, x, s, anchor):
    w = TW(text, s)
    return x - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)


def PT(text, x, y, scale=2, fill="#000", anchor="start", extra=""):
    """Pixel text drawn at scale 1 and scaled up: same pixels, much smaller files."""
    return f'<path fill="{fill}" transform="translate({_x(text, x, scale, anchor):g} {y}) scale({scale})" d="{_d(text)}"{extra}/>'


def say(text, x, y, s=3, fill=INK, shadow=SHADOW, anchor="start"):
    """GBA text: ink with a light shadow to the right, below and diagonal (one path, reused)."""
    if not shadow:
        return PT(text, x, y, s, fill, anchor)
    i, x0 = next(_ids), _x(text, x, s, anchor)
    out = f'<defs><path id="t{i}" transform="scale({s})" d="{_d(text)}"/></defs><g transform="translate({x0:g} {y})">'
    out += f'<g fill="{shadow}"><use href="#t{i}" x="{s}"/><use href="#t{i}" y="{s}"/><use href="#t{i}" x="{s}" y="{s}"/></g>'
    return out + f'<use href="#t{i}" fill="{fill}"/></g>'


def tbox(x, y, w, h, u=3, band=EM, inner=WHITE):
    """Emerald-style text frame: dark outline, coloured band, thin dark line, light interior."""
    return (cham(x, y, w, h, 2 * u, INK) + cham(x + u, y + u, w - 2 * u, h - 2 * u, 2 * u, band)
            + R(x + u * 2, y + u * 2, w - u * 4, u, EML if band == EM else CREAM2)  # band highlight
            + cham(x + 3 * u, y + 3 * u, w - 6 * u, h - 6 * u, u, INK)
            + cham(x + 4 * u, y + 4 * u, w - 8 * u, h - 8 * u, u, inner))


def arrow(x, y, s=3, fill="#E05038"):
    return f'<g class="blink">{PT("▼", x, y, scale=s, fill=fill)}</g>'


def dialog(x, y, w, lines, last=False, s=3):
    step = 8 * s + 10
    h = 36 + len(lines) * step + 4
    out = tbox(x, y, w, h)
    for i, ln in enumerate(lines):
        out += say(ln, x + 30, y + 26 + i * step, s)
    ax, ay = x + w - 44, y + h - 40
    out += arrow(ax, ay) if last else ""
    return out, h


def dither(x, y, w, h, c1, c2, p=4):
    """Checkerboard band blending c1 (top) into c2."""
    out = R(x, y, w, h, c1)
    for row in range(0, h, p):
        off = (row // p) % 2 * p
        out += f'<path fill="{c2}" d="' + "".join(f"M{x+cx} {y+row}h{p}v{p}h{-p}z" for cx in range(off, w, 2 * p)) + '"/>'
    return out


# ---------------------------------------------------------------- 1 title screen
def title():
    W, H = 860, 450
    sx, sy, sw, sh = 34, 28, 792, 380
    b = cham(0, 0, W, H, 16, "#A8A8B0") + cham(4, 4, W - 8, H - 8, 14, GREY)
    b += cham(sx - 10, sy - 10, sw + 20, sh + 20, 8, "#4A4A58")  # screen lens
    b += R(14, 120, 8, 8, "#40D070", ' class="tw2"')
    b += PT(UP(f"{P['first']} {P['last']}  •  {P['ribbon']}"), W // 2, H - 26, 2, "#3A3A44", anchor="middle")
    s = f'<svg x="{sx}" y="{sy}" width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}">'
    bands = [(0, "#142A20"), (64, "#1C4430"), (118, "#24603E"), (166, "#2E8450"), (206, "#48A868"), (236, "#7CC890")]
    for i, (y0, c) in enumerate(bands):
        y1 = bands[i + 1][0] if i + 1 < len(bands) else 270
        s += R(0, y0, sw, y1 - y0, c)
        if i + 1 < len(bands):
            s += dither(0, y1 - 8, sw, 8, c, bands[i + 1][1])
    stars = [(40, 22), (118, 44), (196, 14), (590, 30), (668, 12), (742, 48), (20, 80), (770, 92)]
    for i, (x, y) in enumerate(stars):
        s += f'<g class="{"tw" if i % 2 else "tw2"}">' + R(x, y, 4, 4, CREAM) + R(x - 4, y, 4, 4, EMP) + R(x + 4, y, 4, 4, EMP) + R(x, y - 4, 4, 4, EMP) + R(x, y + 4, 4, 4, EMP) + "</g>"
    def cloud(x, y, k):
        return (R(x + 8 * k, y, 24 * k, 4 * k, CREAM) + R(x, y + 4 * k, 48 * k, 4 * k, CREAM)
                + R(x + 4 * k, y + 8 * k, 56 * k, 4 * k, "#D8E8C8") + R(x + 16 * k, y + 12 * k, 32 * k, 4 * k, "#B8D8B0"))
    s += cloud(40, 176, 2) + cloud(612, 158, 2) + cloud(300, 214, 1) + cloud(700, 222, 1)
    far = [6, 7, 9, 12, 14, 15, 13, 11, 10, 12, 16, 19, 21, 20, 17, 14, 12, 11, 13, 15, 14, 12, 9, 8, 10, 13, 17, 20, 22, 21, 18, 15, 13, 12, 14, 16, 18, 17, 14, 11, 9, 8, 7, 9, 12, 15, 18, 20, 19, 16, 13, 10, 8, 7, 9, 11, 13, 12, 10, 8, 7, 6]
    cw = sw / len(far)
    for i, hgt in enumerate(far):
        x = int(i * cw) // 4 * 4
        s += R(x, 270 - hgt * 4, int(cw) + 8, hgt * 4, "#5E9A80")
        s += R(x, 270 - hgt * 4, int(cw) + 8, 4, "#8CC0A0")
    near = [3, 4, 6, 8, 9, 8, 6, 5, 4, 5, 7, 9, 10, 9, 7, 5, 4, 3, 3, 4, 6, 7, 6, 4, 3, 4, 5, 7, 8, 7, 5, 4]
    cw = sw / len(near)
    for i, hgt in enumerate(near):
        x = int(i * cw) // 4 * 4
        s += R(x, 278 - hgt * 4, int(cw) + 8, hgt * 4, TEALD)
    s += R(0, 274, sw, 46, "#3C8C88") + R(0, 274, sw, 4, "#78C0B0")
    waves = "".join(R(x + (y // 8 % 2) * 24, y, 16, 4, "#9CD8C8") for y in (286, 298, 310) for x in range(8, sw, 72))
    s += f'<g class="wave">{waves}</g>'
    s += R(0, 318, sw, 6, "#E8D8A8") + R(0, 324, sw, sh - 324, EM) + dither(0, 324, sw, 8, "#E8D8A8", EM)
    tufts = ""
    for x in [x for x in range(10, sw, 44) if x < 220 or x > 600]:
        y = 340 + (x * 7) % 26 if x < 220 else 330
        tufts += R(x, y, 4, 8, EMD) + R(x + 8, y - 4, 4, 12, EMD) + R(x + 16, y, 4, 8, EMD) + R(x + 4, y + 8, 16, 4, EMD)
    s += tufts
    # title lettering: dark outline, drop shadow, two-tone fill
    s += ('<defs><linearGradient id="tf" x1="0" y1="0" x2="0" y2="1">'
          f'<stop offset=".55" stop-color="{CREAM}"/><stop offset=".55" stop-color="{EMP}"/></linearGradient></defs>')
    for word, y0 in ((UP(P["first"]), 40), (UP(P["last"]), 112)):
        sc = 8
        cx = sw // 2 - 2
        for bx in (0, 4):
            s += PT(word, cx + bx + 8, y0 + 8, sc, "#0C1C14", anchor="middle")
        for dx in (-4, 0, 4, 8):
            for dy in (-4, 0, 4):
                s += PT(word, cx + dx, y0 + dy, sc, INK, anchor="middle")
        for bx in (0, 4):
            s += PT(word, cx + bx, y0, sc, "url(#tf)", anchor="middle")
    # version ribbon
    ribbon, tag, user = UP(P["ribbon"]), UP(P["tagline"]), UP(P["username"])
    rw = TW(ribbon, 3) + 48
    s += cham(sw // 2 - rw // 2, 196, rw, 36, 4, INK) + cham(sw // 2 - rw // 2 + 4, 200, rw - 8, 28, 4, EM)
    s += R(sw // 2 - rw // 2 + 8, 204, rw - 16, 3, EML)
    s += say(ribbon, sw // 2, 207, 3, CREAM, EMD, "middle")
    def plate_behind(text, cx, y, sc, anchor="middle", pad=10):
        w = TW(text, sc) + 2 * pad
        x = cx - w / 2 if anchor == "middle" else cx - w + pad
        return cham(int(x), y - 6, int(w), 7 * sc + 12, 3, INK, ' fill-opacity=".82"')
    s += plate_behind(tag, sw // 2, 284, 2)
    s += say(tag, sw // 2, 284, 2, CREAM, None, "middle")
    s += plate_behind("PRESS START", sw // 2, 334, 3)
    s += f'<g class="blink">{say("PRESS START", sw // 2, 334, 3, CREAM, None, "middle")}</g>'
    s += plate_behind(user, sw - 14, 358, 2, "end")
    s += say(user, sw - 14, 358, 2, CREAM, None, "end")
    s += "</svg>"
    svg("title.svg", W, H, b + s, html.escape(ALT["title"]))


# ---------------------------------------------------------------- 2 new game intro
INTRO = [[UP(ln) for ln in box] for box in P["intro"]]


def intro():
    W = 860
    b = ""
    # menu window, as on the Emerald start menu
    mw = 300
    b += tbox(0, 0, mw, 132)
    b += say("▶", 26, 30, 3) + say("NEW GAME", 56, 30, 3) + say("OPTION", 56, 76, 3, "#9A9A92", None)
    # stage: the dark gradient + spotlight platform from the intro
    stx, stw = mw + 16, W - mw - 16
    b += cham(stx, 0, stw, 132, 6, INK)
    for i, c in enumerate(["#16281E", "#1C3426", "#22402E", "#284C36"]):
        b += R(stx + 4, 4 + i * 31, stw - 8, 31, c)
    px = stx + stw // 2
    for w, y, c in ((220, 92, "#3E7058"), (200, 88, "#5E9A80"), (160, 84, "#8CC0A0"), (200, 100, "#2E5844"), (160, 104, "#24463A")):
        b += R(px - w // 2, y, w, 8, c)
    b += say("PROF.'S LAB · NEW GAME", px, 30, 2, CREAM, INK, "middle")
    b += PT("A NEW SAVE FILE WAS CREATED.", px, 56, 2, EMP, anchor="middle")
    y = 154
    for i, ln in enumerate(INTRO):
        d, h = dialog(0, y, W, ln, last=i == len(INTRO) - 1)
        b += d
        y += h + 18
    svg("intro.svg", W, y - 18, b, html.escape(ALT["intro"]))


# ---------------------------------------------------------------- 3 trainer card
STACK = [(UP(p), UP(c), UP(b), [UP(i) for i in items]) for p, c, b, items in P["bag"]]  # (pocket, category, badge, items)


def portrait_uri():
    """Trainer photo for the card frame, as an embedded data URI (an SVG shown via <img> can't load files).
    Any photo works: it is centre-cropped to the frame's 17:22 shape. Returns None when no photo is set."""
    if not P["photo"]:
        return None
    path = os.path.join(HERE, "..", P["photo"])
    if not os.path.isfile(path):
        raise ProfileError(f"[trainer] photo: can't find {P['photo']} (path is relative to the 04-emerald folder)")
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise ProfileError("[trainer] photo needs Pillow: run  pip install pillow")
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w, h = im.size
    tw = min(w, round(h * 17 / 22))
    th = round(tw * 22 / 17)
    im = im.crop(((w - tw) // 2, (h - th) // 2, (w + tw) // 2, (h + th) // 2))
    buf = io.BytesIO()
    if P["photo_style"] == "pixel":  # GBA look: 68x88 pixels, 24 colours, no dithering, blown up with hard edges
        im = im.resize((68, 88), Image.BOX).quantize(colors=24, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        im.convert("RGB").resize((340, 440), Image.NEAREST).save(buf, "PNG", optimize=True)
        mime = "png"
    else:
        im.resize((340, 440), Image.LANCZOS).save(buf, "JPEG", quality=85, optimize=True)
        mime = "jpeg"
    return f"data:image/{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def badge(cx, cy, kind, col):
    """Small original badge shapes (pixel geometry, not game badges)."""
    shapes = {
        0: ["00111100", "01111110", "11100111", "11000011", "11000011", "11100111", "01111110", "00111100"],
        1: ["00011000", "00111100", "01111110", "11111111", "11111111", "01111110", "00111100", "00011000"],
        2: ["00011000", "00011000", "11111111", "01111110", "00111100", "01100110", "11000011", "00000000"],
        3: ["11111111", "10000001", "10111101", "10100101", "10100101", "10111101", "10000001", "11111111"],
        4: ["00111000", "01111100", "11111110", "11111111", "11111111", "01111111", "00000000", "00000000"],
        5: ["00011000", "00111100", "01111110", "01111110", "11111111", "11111111", "01111110", "00111100"],
    }
    p, out = 5, ""
    for r, row in enumerate(shapes[kind]):
        for c, bit in enumerate(row):
            if bit == "1":
                out += R(cx - 20 + c * p, cy - 20 + r * p, p, p, col)
    out += R(cx - 20 + 2 * p, cy - 20 + 2 * p, p, p, CREAM) if kind != 3 else ""
    return out


def trainer():
    W, H = 860, 430
    b = cham(0, 0, W, H, 12, INK) + cham(4, 4, W - 8, H - 8, 10, EM)
    b += "".join(R(8, y, W - 16, 3, "#38B068") for y in range(16, H - 12, 8))  # card texture
    b += R(8, 8, W - 16, 4, EML)
    b += say("TRAINER CARD", 34, 30, 4, CREAM, EMD)
    tid = UP(P["id"])
    idw = max(TW(tid, 2) + 20, TW("IDNO.", 3))
    b += say("IDNo.", W - 34 - idw, 30, 3, CREAM, EMD)
    b += cham(W - 34 - idw, 56, idw, 26, 3, INK) + R(W - 31 - idw, 59, idw - 6, 20, CREAM) + PT(tid, W - 44, 62, 2, INK, anchor="end")
    # info panel
    px, py, pw, ph = 30, 90, 600, 226
    b += cham(px, py, pw, ph, 6, INK) + cham(px + 3, py + 3, pw - 6, ph - 6, 6, CREAM)
    rows = [("NAME", UP(P["name"])), ("CLASS", UP(P["class"])), ("STATUS", "● " + UP(P["status"])), ("PRONOUNS", UP(P["pronouns"]))]
    for i, (k, v) in enumerate(rows):
        y = py + 18 + i * 40
        b += say(k, px + 22, y, 3)
        col = EMD if k == "STATUS" else INK
        b += say(v, px + pw - 22, y, 3, col, SHADOW, "end")
        b += "".join(R(x, y + 28, 6, 3, SHADOW) for x in range(px + 22, px + pw - 22, 12))
    y = py + 16 + 4 * 40 + 4
    b += say("MINDSET", px + 22, y, 2, TEAL, None)
    b += say(UP(P["mindset"]), px + 22, y + 18, 2, INK)
    # portrait frame: the trainer's photo if profile.toml sets one, else a monogram
    fx, fy, fw, fh = 654, 90, 176, 226
    b += cham(fx, fy, fw, fh, 6, INK) + cham(fx + 3, fy + 3, fw - 6, fh - 6, 6, "#9CD0A8")
    photo = portrait_uri()
    if photo:
        rendering = ' style="image-rendering:pixelated"' if P["photo_style"] == "pixel" else ""
        b += (f'<image x="{fx + 3}" y="{fy + 3}" width="{fw - 6}" height="{fh - 6}" href="{photo}" '
              f'preserveAspectRatio="xMidYMid slice"{rendering}/>')
        b += cham(fx + 30, fy + fh - 40, fw - 60, 28, 4, INK, ' fill-opacity=".85"') + say("TRAINER", fx + fw // 2, fy + fh - 33, 2, CREAM, None, "middle")
    else:
        mono = UP(P["monogram"])
        b += "".join(R(fx + 3, y, fw - 6, 4, "#8CC498") for y in range(fy + 10, fy + fh - 6, 12))
        b += PT(mono, fx + fw // 2 + 6, fy + 52 + 6, 7, EMD, anchor="middle") + PT(mono, fx + fw // 2, fy + 52, 7, CREAM, anchor="middle")
        b += cham(fx + 18, fy + 150, fw - 36, 40, 4, INK) + say("TRAINER", fx + fw // 2, fy + 163, 2, CREAM, None, "middle")
    # badge strip: six stack categories + two empty sockets
    by = 324
    b += cham(30, by, 800, 88, 6, INK) + R(34, by + 4, 792, 3, "#3A4A3A")
    cols = ["#E8C048", "#78B0E0", "#E07898", "#B8B8C8", "#90D8D0", "#E89858"]
    for i in range(8):
        cx = 30 + 50 + i * 100
        b += cham(cx - 28, by + 10, 56, 50, 4, "#3A4A3A")
        if i < 6:
            b += badge(cx, by + 36, i, cols[i]) + PT(STACK[i][2], cx, by + 68, 2, CREAM, anchor="middle")
        else:
            b += PT("?", cx, by + 26, 3, "#5A6A5A", anchor="middle") + PT("SOON", cx, by + 68, 2, "#5A6A5A", anchor="middle")
    svg("trainer-card.svg", W, H, b, html.escape(ALT["trainer-card"]))


# ---------------------------------------------------------------- 4 party plates
PARTY = [(dex, UP(sp), UP(it), note) for dex, sp, it, note in P["party"]]  # (dex, species, interest, note)


def plate(i, dex, name, interest, line):
    W, H = 330, 84
    sel = i == 0
    edge = "#E86848" if sel else INK
    b = cham(0, 0, W, H, 8, edge) + cham(3, 3, W - 6, H - 6, 6, INK if sel else TEALD)
    b += cham(6, 6, W - 12, H - 12, 6, "#3A8C5C" if sel else TEAL)
    b += R(10, 9, W - 20, 3, EML if sel else "#7CA28C")
    b += say(name, 16, 18, 2, CREAM, INK)
    b += PT(f"No.{dex:03d}", W - 16, 18, 2, EMP if sel else "#C8DCC8", anchor="end")
    # interest chip
    cw = TW(interest, 2) + 18
    b += cham(16, 44, cw, 26, 3, INK) + R(19, 47, cw - 6, 20, CREAM) + PT(interest, 25, 50, 2, EMD)
    # decorative HP-style bar, always full
    bx = 16 + cw + 10
    bw = W - 16 - bx
    if bw > 70:
        b += cham(bx, 46, bw, 22, 3, INK) + PT("HP", bx + 6, 50, 2, "#F8D048") + R(bx + 32, 51, bw - 36, 12, CREAM) + R(bx + 34, 53, bw - 40, 8, "#48D068")
    svg(f"party-{i+1}.svg", W, H, b, html.escape(ALT[f"party-{i+1}"]))


def party_frames():
    W = 860
    b = cham(0, 0, W, 64, 6, INK) + cham(4, 4, W - 8, 56, 6, TEAL)
    b += "".join(R(x, 8, 4, 48, "#507A64") for x in range(12, W - 8, 16))
    b += cham(16, 12, 300, 40, 4, INK) + cham(19, 15, 294, 34, 4, EM) + say("POKéMON PARTY", 34, 23, 3, CREAM, EMD)
    b += say("6 / 6 · ONE PER INTEREST", W - 24, 26, 2, CREAM, INK, "end")
    svg("party-top.svg", W, 64, b, "Pokémon party menu header.")
    d, h = dialog(0, 0, W, ["CHOOSE A POKéMON.  (HP BARS ARE DECORATIVE:", "EVERY INTEREST IS AT FULL CURIOSITY.)"], last=True)
    svg("party-bottom.svg", W, h, d, "Choose a Pokémon. HP bars are decorative.")


# ---------------------------------------------------------------- 5 bag
def bag():
    W = 860
    cw, ch, gap = 260, 314, 14
    top = 80
    H = top + 2 * ch + gap + 22 + 114
    b = cham(0, 0, W, H, 12, INK) + cham(4, 4, W - 8, H - 8, 10, "#E8D8A8")
    b += "".join(R(8, y, W - 16, 4, "#E0CE98") for y in range(12, H - 8, 12))
    title = UP(f"{P['first']}'s bag")
    tw = TW(title, 3) + 26
    b += cham(20, 16, tw, 46, 4, INK) + cham(23, 19, tw - 6, 40, 4, EM) + say(title, 36, 30, 3, CREAM, EMD)
    b += say(f"6 POCKETS · {N_ITEMS} ITEMS", W - 24, 32, 2, INK, CREAM, "end")
    for k, (pocket, cat, _, items) in enumerate(STACK):
        x = 26 + (k % 3) * (cw + gap)
        y = top + (k // 3) * (ch + gap)
        b += cham(x, y, cw, ch, 6, INK) + cham(x + 3, y + 3, cw - 6, 54, 4, EMD if k else EM)
        b += say(f"◀ {pocket} ▶", x + cw // 2, y + 11, 2, CREAM, INK, "middle")
        b += PT(cat, x + cw // 2, y + 34, 2, EMP, anchor="middle")
        b += cham(x + 3, y + 60, cw - 6, ch - 63, 4, WHITE)
        for j, it in enumerate(items + ["CANCEL"]):
            iy = y + 76 + j * 27
            label = f"TM{j+1:02d} {it}" if k == 0 and it != "CANCEL" else it
            if j == 0:
                b += PT("▶", x + 14, iy, 2, "#E05038")
            b += say(label, x + 34, iy, 2, INK if it != "CANCEL" else TEAL)
    d, h = dialog(20, H - 122, W - 40, ["TOOLS? WHATEVER GETS THE JOB DONE.", "▶ = FIRST PICK IN EACH POCKET."], last=True)
    b += d
    svg("bag.svg", W, H, b, html.escape(ALT["bag"]))


# ---------------------------------------------------------------- 6 save screen
def save_frames():
    W = 860
    b = tbox(0, 0, 420, 196)
    info = [("PLAYER", UP(P["first"])), ("STATUS", UP(P["status"])), ("PARTY", "6"), ("BAG", f"{N_ITEMS} ITEMS")]
    for i, (k, v) in enumerate(info):
        b += say(k, 28, 26 + i * 38, 3) + say(v, 392, 26 + i * 38, 3, EMD, SHADOW, "end")
    b += tbox(436, 0, 424, 196, band=TEAL)
    b += say("SAVE FILE", 464, 26, 3, INK) + say("LOCATION:", 464, 68, 2, TEAL, None) + say("GITHUB.COM", 464, 88, 3, INK)
    b += say("DATA: LIVE FROM GITHUB", 464, 130, 2, TEAL, None) + say("UPDATES ITSELF.", 464, 150, 2, TEAL, None)
    d, h = dialog(0, 210, 640, ["WOULD YOU LIKE TO SAVE THE GAME?"])
    b += d
    b += tbox(656, 210, 204, h) + say("▶YES", 682, 210 + h // 2 - 10, 3) + say("NO", 796, 210 + h // 2 - 10, 3)
    svg("save-top.svg", W, 210 + h, b, html.escape(ALT["save-top"]))
    d, h = dialog(0, 0, W, ["SAVING... DON'T TURN OFF THE POWER.", UP(f"{P['first']} saved the game.")], last=True)
    svg("save-bottom.svg", W, h, d, html.escape(ALT["save-bottom"]))


# ---------------------------------------------------------------- 7 badge case
def badge_case():
    W = 860
    b = cham(0, 0, W, 72, 8, INK) + cham(4, 4, W - 8, 64, 8, "#7A5A38") + R(8, 8, W - 16, 4, "#A88058")
    b += "".join(R(8, y, W - 16, 2, "#6A4C30") for y in range(20, 64, 10))
    b += cham(W // 2 - 170, 14, 340, 44, 4, INK) + cham(W // 2 - 167, 17, 334, 38, 4, "#E8C048")
    b += say("BADGE CASE", W // 2, 25, 3, INK, "#F8E088", "middle")
    svg("badge-top.svg", W, 72, b, "Badge case lid.")
    d, h = dialog(0, 0, W, ["TROPHIES COME FROM PUBLIC GITHUB ACTIVITY.", "MORE BADGES AWAIT ON THE ROAD AHEAD."], last=True)
    svg("badge-bottom.svg", W, h, d, "Trophies are earned from public GitHub activity.")


# ---------------------------------------------------------------- 8 route map (progress) + activity frame
def route():
    W, H = 860, 250
    b = cham(0, 0, W, H, 10, INK) + cham(4, 4, W - 8, H - 8, 8, "#3C8C88")
    b += "".join(R(x + (y // 12 % 2) * 20, y, 12, 3, "#5AA49C") for y in range(18, H - 12, 12) for x in range(16, W - 20, 40))
    # land mass
    b += cham(24, 56, W - 48, 150, 12, "#2E5844") + cham(28, 60, W - 56, 142, 12, "#78B860") + R(32, 64, W - 64, 4, "#A0D080")
    b += "".join(R(x, y, 8, 4, "#68A850") for y in range(76, 196, 16) for x in range(40 + (y // 16 % 2) * 16, W - 40, 32))
    names = ["LEARN", "BUILD", "SHIP", "IMPROVE", "REPEAT"]
    xs = [110 + i * 160 for i in range(5)]
    ry = 110
    b += R(xs[0], ry - 4, xs[-1] - xs[0], 8, "#F0E0A0") + R(xs[0], ry + 4, xs[-1] - xs[0], 2, "#B89848")
    # loop road back from REPEAT to LEARN
    b += R(xs[-1] - 4, ry, 8, 62, "#F0E0A0") + R(xs[0] - 4, ry, 8, 62, "#F0E0A0") + R(xs[0] - 4, ry + 58, xs[-1] - xs[0] + 8, 8, "#F0E0A0")
    b += PT("◀", W // 2, ry + 56, 2, "#B89848", anchor="middle")
    for i, (x, n) in enumerate(zip(xs, names)):
        cur = n == "BUILD"
        b += R(x - 16, ry - 16, 32, 32, INK) + R(x - 12, ry - 12, 24, 24, "#E86848" if cur else EM) + R(x - 12, ry - 12, 24, 4, "#F8A088" if cur else EML)
        lw = TW(n, 2) + 14
        b += cham(x - lw // 2, ry - 50, lw, 24, 3, INK) + PT(n, x, ry - 45, 2, CREAM, anchor="middle")
        if cur:
            b += f'<g class="blink">{R(x - 22, ry - 22, 44, 4, CREAM)}{R(x - 22, ry + 18, 44, 4, CREAM)}{R(x - 22, ry - 22, 4, 44, CREAM)}{R(x + 18, ry - 22, 4, 44, CREAM)}</g>'
    b += cham(16, 12, 330, 38, 4, INK) + cham(19, 15, 324, 32, 4, EM) + say("ADVENTURE ROUTE", 32, 23, 3, CREAM, EMD)
    b += say("YOU ARE HERE: BUILD", W - 24, 26, 2, CREAM, INK, "end")
    b += cham(16, 212, W - 32, 26, 4, INK) + PT("NO LEVELS, NO PERCENTAGES. JUST THE LOOP.", W // 2, 218, 2, CREAM, anchor="middle")
    svg("route.svg", W, H, b, "Adventure route: learn, build, ship, improve, repeat, looping. You are here: build.")
    # map frame header for the self-hosted route log
    b = cham(0, 0, W, 56, 8, INK) + cham(4, 4, W - 8, 48, 6, TEALD)
    b += "".join(R(x, 8, 2, 40, "#4A7060") for x in range(12, W - 8, 12))
    b += cham(16, 9, 290, 38, 4, INK) + cham(19, 12, 284, 32, 4, EM) + say("REGION MAP", 32, 20, 3, CREAM, EMD)
    b += say("HOENN · ROUTE 31 DAYS", W - 24, 22, 2, CREAM, INK, "end")
    svg("map-top.svg", W, 56, b, "Region map header for the route log.")


def snake_box():
    d, h = dialog(0, 0, 860, ["SOMETHING IS RUSTLING IN THE TALL GRASS...", "IT'S EATING THE CONTRIBUTION SQUARES!"], last=True)
    svg("snake-box.svg", 860, h, d, "Something is rustling in the tall grass. It is eating the contribution squares.")


# ---------------------------------------------------------------- 9 link cable
SOCIALS = [("WEBSITE", "THEWILFULYOUTH.DEV"), ("LINKEDIN", "/IN/ANURAGBHOWMICK"), ("GITHUB", "THE-WILFUL-YOUTH"),
           ("GMAIL", "SEND A MAIL"), ("INSTAGRAM", "@THE_WILFUL_YOUTH"), ("DISCORD", "OLD INVITE")]


def link():
    W, H = 860, 260
    b = cham(0, 0, W, H, 10, INK) + cham(4, 4, W - 8, H - 8, 8, "#3A5248")
    b += "".join(R(8, y, W - 16, 2, "#344A40") for y in range(10, H - 8, 6))
    b += cham(16, 12, 280, 38, 4, INK) + cham(19, 15, 274, 32, 4, EM) + say("TRADE CENTER", 32, 23, 3, CREAM, EMD)
    b += say("LINK CABLE: CONNECTED", W - 24, 26, 2, EMP, INK, "end")

    def gba(x, y, who, right=False):
        o = cham(x, y, 190, 116, 14, INK) + cham(x + 4, y + 4, 182, 108, 12, "#9A8CC8") + R(x + 8, y + 8, 174, 4, "#B8ACE0")
        o += cham(x + 44, y + 18, 102, 72, 4, "#4A4A58") + R(x + 52, y + 26, 86, 56, "#B8E8B0")
        o += PT(who, x + 95, y + 46, 2, INK, anchor="middle")
        o += R(x + 16, y + 48, 8, 24, INK) + R(x + 8, y + 56, 24, 8, INK)  # d-pad
        o += R(x + 162, y + 44, 12, 12, "#C04868") + R(x + 150, y + 60, 12, 12, "#C04868")
        return o
    b += gba(40, 76, "YOU") + gba(W - 230, 76, "ANURAG")
    # cable with plugs
    cy = 134
    b += R(230, cy - 4, 400, 8, "#6A5AA0") + R(230, cy - 4, 400, 2, "#9A8CC8")
    for x in (226, 614):
        b += R(x, cy - 12, 20, 24, INK) + R(x + 4, cy - 8, 12, 16, GREY)
    b += f'<svg x="246" y="{cy-8}" width="368" height="16"><g class="pulse">' + "".join(R(-260 + k * 64, 4, 16, 8, "#F8E088") for k in range(10)) + "</g></svg>"
    b += cham(330, cy + 26, 200, 30, 4, INK) + PT("DATA LINK", 430, cy + 34, 2, EMP, anchor="middle")
    b += cham(330, cy - 58, 200, 30, 4, INK) + PT("● OK  ● OK", 430, cy - 50, 2, "#48D068", anchor="middle")
    b += PT("CHOOSE A TRADE PARTNER BELOW. EACH ONE IS A REAL LINK.", W // 2, H - 26, 2, CREAM, anchor="middle")
    svg("link-cable.svg", W, H, b, "Trade center: two handhelds joined by a link cable. Choose a trade partner below.")
    for name, sub in SOCIALS:
        w, h = 296, 96  # shown 3 per row at 31% width; generous padding so captions don't crowd edges
        p = tbox(0, 0, w, h, 3, EM if name != "DISCORD" else TEAL)
        p += PT("▶", 24, 22, 3, "#E05038") + say(name, 50, 22, 3)
        p += PT(sub, 24, 58, 2, TEALD)
        assert 24 + TW(sub, 2) <= w - 24 and 50 + TW(name, 3) <= w - 24, f"{name} plate text overflows"
        svg(f"partner-{name.lower()}.svg", w, h, p, f"Trade partner: {name.title()}")


# ---------------------------------------------------------------- 10 credits
def credits():
    W, H = 860, 210
    b = cham(0, 0, W, H, 10, INK) + R(4, 4, W - 8, H - 8, "#142018")
    for i, (x, y) in enumerate([(60, 30), (180, 70), (330, 24), (520, 60), (690, 28), (790, 90), (110, 150), (760, 160)]):
        b += R(x, y, 4, 4, EMP, f' class="{"tw" if i % 2 else "tw2"}"')
    b += say("THE END", W // 2, 40, 5, CREAM, EMD, "middle")
    b += say("THANKS FOR PLAYING!", W // 2, 96, 3, EML, INK, "middle")
    b += say("LEARNING BY BUILDING · AI + SYSTEMS + DESIGN", W // 2, 136, 2, CREAM, INK, "middle")
    b += f'<g class="blink">{say("PRESS START TO PLAY AGAIN", W // 2, 170, 2, EMP, INK, "middle")}</g>'
    svg("credits.svg", W, H, b, "The end. Thanks for playing. Learning by building, AI plus systems plus design.")


# ---------------------------------------------------------------- README sync (alt texts, party sprites, text version)
README = os.path.join(HERE, "..", "README.md")
SPRITE = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/versions/generation-iii/emerald/{}.png"
A = lambda s: html.escape(s, quote=False).replace('"', "&quot;")  # attribute-safe, keeps apostrophes readable


def replace_between(s, start, end, new, what):
    i = s.find(start)
    j = s.find(end, i + len(start)) if i >= 0 else -1
    if i < 0 or j < 0:
        raise ProfileError(f"README.md: can't find the {what} (was that part edited by hand?)")
    return s[:i + len(start)] + new + s[j:]


def sync_readme():
    with open(README, encoding="utf-8") as f:
        s = f.read()
    slots = [f'<img src="{SPRITE.format(dex)}" width="7%" alt="{A(sp)}">&nbsp;<img src="assets/party-{i}.svg" width="40%" alt="{A(ALT[f"party-{i}"])}">'
             for i, (dex, sp, _, _) in enumerate(P["party"], 1)]
    s = replace_between(s, 'alt="Pokémon party menu">\n\n', '\n\n<img src="assets/party-bottom.svg"',
                        "<br><br>\n\n" + "\n&nbsp;&nbsp;&nbsp;\n".join(slots[0:2]) + "\n<br><br>\n" + "\n&nbsp;&nbsp;&nbsp;\n".join(slots[2:4]) + "\n<br><br>\n" + "\n&nbsp;&nbsp;&nbsp;\n".join(slots[4:6]) + "\n\n<br><br>", "party block")
    for key in ("title", "trainer-card", "bag", "save-top", "save-bottom"):
        s, n = re.subn(r'(<img src="assets/%s\.svg"[^>]*?\balt=")[^"]*"' % re.escape(key), lambda m: m.group(1) + A(ALT[key]) + '"', s)
        if n != 1:
            raise ProfileError(f"README.md: expected exactly one assets/{key}.svg image, found {n}")
    start, end = "(everything the screens say)</summary>\n<br>\n\n", "\n\n</details>"
    old = replace_between(s, start, end, "\x00", "text version").split("\x00")  # just to locate it
    block = s[len(old[0]):len(s) - len(old[1])]
    partners = next((ln for ln in block.splitlines() if ln.startswith("**Trade partners:**")), None)
    if not partners:
        raise ProfileError("README.md: the text version lost its **Trade partners:** line; restore it from git")
    text = "\n".join([
        f"**{P['name']}** · `{P['username']}` · {P['tagline']}", "",
        f"{P['class']} · {P['pronouns']} · Status: {P['status']}",
        " ".join(" ".join(box) for box in P["intro"]), "",
        f"**Mindset:** {P['mindset']}", "",
        "**Party (interests):** " + " · ".join(f"{sp}: {it}" for _, sp, it, _ in P["party"]), "",
        "**Bag (tech stack)**",
        *[f"- {p}, {c}: {', '.join(items)}" for p, c, _, items in P["bag"]], "",
        partners,
    ])
    s = replace_between(s, start, end, text, "text version")
    with open(README, "w", encoding="utf-8") as f:
        f.write(s)
    print("README.md synced")


if __name__ == "__main__":
    assert TW("AB", 2) == 22
    try:
        title(); intro(); trainer()
        for i, p in enumerate(PARTY):
            plate(i, *p)
        party_frames(); bag(); save_frames(); badge_case(); route(); snake_box(); link(); credits()
        sync_readme()
    except ProfileError as e:
        sys.exit(f"profile.toml problem: {e}")
