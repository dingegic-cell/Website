"""Builds the 24hcut logo files as SVG (PNGs: node render_png.js). Usage: python3 build_logo.py [concepts]"""
import sys, math
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen

# ---------- wordmark glyphs (Outfit 800 as paths, no font needed) ----------
font = instantiateVariableFont(TTFont("../assets/fonts/outfit-latin-wght-normal.woff2"), {"wght": 800})
GS, CMAP, HMTX = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
TRACK = 0  # font units
def glyphs(text):
    x, out = 0, []
    for ch in text:
        g = CMAP[ord(ch)]; pen = SVGPathPen(GS); GS[g].draw(pen)
        out.append((x, pen.getCommands())); x += HMTX[g][0] + TRACK
    return out, x - TRACK

GOLD = '<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb02e"/><stop offset=".5" stop-color="#ffe9a8"/><stop offset="1" stop-color="#ffc83d"/></linearGradient>'
BRAND = '<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c5cff"/><stop offset=".55" stop-color="#22d3ee"/><stop offset="1" stop-color="#ff4fa3"/></linearGradient>'
GLOW = '<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#7c5cff" stop-opacity=".45"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/></radialGradient>'
# play triangle (rounded), cut diagonally in two; centred on (100,100)
TRI = '<polygon points="84,74 84,126 126,100" fill="{c}" stroke="{c}" stroke-width="16" stroke-linejoin="round"/>'
CLIPS = ('<clipPath id="top"><polygon points="0,0 200,0 200,36 0,160"/></clipPath>'
         '<clipPath id="bot"><polygon points="0,168 200,44 200,200 0,200"/></clipPath>')

def arc(cx, cy, r, a0, a1):
    """SVG arc path from angle a0 to a1 (degrees, 0 = 12 o'clock, clockwise)"""
    p = lambda a: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    return f"M{x0:.2f},{y0:.2f} A{r},{r} 0 {1 if a1 - a0 > 180 else 0} 1 {x1:.2f},{y1:.2f}"

def mark(play="#fff"):
    """gold clock ring (almost full = 'done within 24 h') around a cut play button"""
    return (f'<circle cx="100" cy="100" r="72" fill="none" stroke="#ffc83d" stroke-opacity=".16" stroke-width="11"/>'
            f'<path d="{arc(100, 100, 72, 0, 300)}" fill="none" stroke="url(#gold)" stroke-width="11" stroke-linecap="round"/>'
            f'<circle cx="100" cy="28" r="5.5" fill="#fff2c4"/>'
            f'<g clip-path="url(#top)">{TRI.format(c=play)}</g>'
            f'<g clip-path="url(#bot)" transform="translate(2.5,2.5)">{TRI.format(c=play)}</g>')

def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{GOLD}{BRAND}{GLOW}{CLIPS}{defs}</defs>{body}</svg>\n')

def wordmark(x, baseline, s, cut_color, uid, gold=("#ffb02e", "#ffe9a8", "#ffc83d")):
    """'24h' in gold + 'cut' in cut_color; returns (svg, defs, width)"""
    g24, a24 = glyphs("24h"); gcut, acut = glyphs("cut")
    paths = lambda gl, x0, fill: "".join(f'<path d="{d}" transform="translate({x0 + xo * s:.2f},{baseline:.2f}) scale({s},{-s})" fill="{fill}"/>' for xo, d in gl)
    w24 = a24 * s; xc = x + (a24 + TRACK) * s
    grad = (f'<linearGradient id="gw{uid}" gradientUnits="userSpaceOnUse" x1="{x}" y1="{baseline - 730 * s:.1f}" x2="{x + w24}" y2="{baseline:.1f}">'
            f'<stop offset="0" stop-color="{gold[0]}"/><stop offset=".5" stop-color="{gold[1]}"/><stop offset="1" stop-color="{gold[2]}"/></linearGradient>'
            f'<mask id="m{uid}" maskUnits="userSpaceOnUse" x="-50" y="-400" width="{x + w24 + 100:.0f}" height="900">{paths(g24, x, "#fff")}</mask>')
    body = (f'<rect x="{x}" y="-400" width="{w24 + 4:.1f}" height="900" fill="url(#gw{uid})" mask="url(#m{uid})"/>' + paths(gcut, xc, cut_color))
    return body, grad, xc + acut * s - x

BG = '<rect width="200" height="200" rx="52" fill="#0d0d16"/><circle cx="100" cy="100" r="95" fill="url(#glow)"/>'
files = {}
if sys.argv[1:] == ["concepts"]:
    files["konzept-a.svg"] = svg(200, 200, BG + mark("#fff"))
    files["konzept-b.svg"] = svg(200, 200, BG + mark("url(#g)"))
else:
    files["24hcut-icon.svg"] = svg(200, 200, BG + mark())
    files["24hcut-icon-weiss.svg"] = svg(200, 200, mark())
    files["24hcut-profilbild.svg"] = svg(200, 200, '<rect width="200" height="200" fill="#0d0d16"/><circle cx="100" cy="100" r="100" fill="url(#glow)"/>'
                                         '<g transform="translate(100,100) scale(.86) translate(-100,-100)">' + mark() + '</g>')
    s = 0.118
    DARK_GOLD = ("#c96a00", "#f2a900", "#d98800")   # stronger gold, readable on white
    for name, col, uid, gold in [("24hcut-logo-hell.svg", "#ffffff", "a", None), ("24hcut-logo-dunkel.svg", "#0b0b12", "b", DARK_GOLD)]:
        wm, d, ww = wordmark(236, 100 + 700 * s / 2, s, col, uid, *( [gold] if gold else []))
        files[name] = svg(int(236 + ww + 8), 200, BG + mark() + wm, d)
    # stacked: icon above wordmark (e.g. for flyers, end card of videos)
    wm, d, ww = wordmark(0, 0, 0.14, "#ffffff", "c")
    sw = max(200, ww) + 20
    # the mask/gradient of the wordmark live in the coordinates of the translated group, so this works
    files["24hcut-logo-gestapelt.svg"] = svg(int(sw), 330, f'<g transform="translate({(sw - 200) / 2:.1f},0)">{BG}{mark()}</g>'
                                            f'<g transform="translate({(sw - ww) / 2:.1f},310)">{wm}</g>', d)
    # profile pictures WITH the name (TikTok/Instagram crop to a circle; everything stays inside it)
    PBG = '<rect width="200" height="200" fill="#0d0d16"/><circle cx="100" cy="100" r="100" fill="url(#glow)"/>'
    play = lambda: (f'<g clip-path="url(#top)">{TRI.format(c="#fff")}</g>'
                    f'<g clip-path="url(#bot)" transform="translate(2.5,2.5)">{TRI.format(c="#fff")}</g>')
    _, a24 = glyphs("24h"); _, acut = glyphs("cut"); adv = a24 + acut
    # A: the gold ring is the frame of the whole picture, play button + name inside
    sA = 128 / adv
    wm, d, ww = wordmark(100 - 64, 138, sA, "#ffffff", "pa")
    files["24hcut-profilbild-name.svg"] = svg(200, 200, PBG
        + f'<circle cx="100" cy="100" r="88" fill="none" stroke="#ffc83d" stroke-opacity=".16" stroke-width="7"/>'
        + f'<path d="{arc(100, 100, 88, 0, 300)}" fill="none" stroke="url(#gold)" stroke-width="7" stroke-linecap="round"/>'
        + '<circle cx="100" cy="12" r="4" fill="#fff2c4"/>'
        + '<g transform="translate(100,72) scale(.62) translate(-104,-100)">' + play() + '</g>' + wm, d)
    # B: icon (ring + play) on top, name below
    sB = 140 / adv
    wm, d, ww = wordmark(100 - 70, 152, sB, "#ffffff", "pb")
    files["24hcut-profilbild-name-b.svg"] = svg(200, 200, PBG
        + '<g transform="translate(100,74) scale(.52) translate(-100,-100)">' + mark() + '</g>' + wm, d)
for n, c in files.items(): open(n, "w").write(c)
print(", ".join(files))
