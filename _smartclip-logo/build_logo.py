"""Builds the Smartclip logo files (SVG; PNGs are rendered by render_png.js)."""
import json
W = json.load(open("wordmark.json"))
GRAD = '''<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c5cff"/><stop offset=".55" stop-color="#22d3ee"/><stop offset="1" stop-color="#ff4fa3"/></linearGradient>'''
GRADH = '''<linearGradient id="gh" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop offset="0" stop-color="#7c5cff"/><stop offset=".55" stop-color="#22d3ee"/><stop offset="1" stop-color="#ff4fa3"/></linearGradient>'''
SPARK = "M0,-1 C0.12,-0.12 0.12,-0.12 1,0 C0.12,0.12 0.12,0.12 0,1 C-0.12,0.12 -0.12,0.12 -1,0 C-0.12,-0.12 -0.12,-0.12 0,-1Z"
TRI = '<polygon points="76,60 76,140 140,100" fill="{c}" stroke="{c}" stroke-width="22" stroke-linejoin="round"/>'
CLIPS = '''<clipPath id="top"><polygon points="0,0 200,0 200,27.6 0,153.4"/></clipPath>
<clipPath id="bot"><polygon points="0,164.4 200,38.6 200,200 0,200"/></clipPath>'''

def mark(c="#fff"):
    """play button cut in two + AI sparkles, in a 200x200 box"""
    return (f'<g clip-path="url(#top)">{TRI.format(c=c)}</g>'
            f'<g clip-path="url(#bot)" transform="translate(3,3)">{TRI.format(c=c)}</g>'
            f'<path d="{SPARK}" transform="translate(151,49) scale(19)" fill="{c}"/>'
            f'<path d="{SPARK}" transform="translate(126,33) scale(7)" fill="{c}" opacity=".85"/>')

def svg(w, h, body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{GRAD}{CLIPS}{defs}</defs>{body}</svg>\n'

def wordmark(x, baseline, s, smart_color):
    """returns svg for 'smartclip' and its width"""
    out = []
    for xo, d in W["smart"]["paths"]:
        out.append(f'<path d="{d}" transform="translate({x + xo * s:.2f},{baseline}) scale({s},{-s})" fill="{smart_color}"/>')
    cx = x + (W["smart"]["adv"] + W["gap"]) * s
    cw = W["clip"]["adv"] * s
    # gradient across the whole word "clip": a gradient rectangle masked by the glyphs
    glyphs = "".join(f'<path d="{d}" transform="translate({cx + xo * s:.2f},{baseline}) scale({s},{-s})" fill="#fff"/>' for xo, d in W["clip"]["paths"])
    mask = f'<mask id="clipword" maskUnits="userSpaceOnUse" x="0" y="0" width="{cx + cw + 10:.0f}" height="200">{glyphs}</mask>'
    out.append(f'<rect x="{cx:.2f}" y="0" width="{cw:.2f}" height="200" fill="url(#gh)" mask="url(#clipword)"/>')
    return "".join(out), GRADH.format(x0=cx, x1=cx + cw) + mask, cx + cw - x

icon_bg = '<rect width="200" height="200" rx="52" fill="url(#g)"/>'
files = {}
files["smartclip-icon.svg"] = svg(200, 200, icon_bg + mark())
files["smartclip-icon-weiss.svg"] = svg(200, 200, mark())
# profile picture: full square (TikTok/Instagram crop it to a circle), mark kept inside the circle
files["smartclip-profilbild.svg"] = svg(200, 200, '<rect width="200" height="200" fill="url(#g)"/>'
                                         '<g transform="translate(100,100) scale(.8) translate(-100,-100)">' + mark() + '</g>')
# horizontal lockups
s = 0.14
for name, col in [("smartclip-logo-hell.svg", "#ffffff"), ("smartclip-logo-dunkel.svg", "#0b0b12")]:
    wm, gdef, ww = wordmark(250, 100 + 731 * s / 2, s, col)
    files[name] = svg(int(250 + ww + 6), 200, icon_bg + mark() + wm, gdef)
for n, c in files.items(): open(n, "w").write(c)
print(list(files))
