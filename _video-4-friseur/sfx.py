"""Noise-only sound effects for "Friseur Frank dreht selbst" (no sine waves, nothing tonal or instrument-like).
Times are design times from video.html, warped by timeline.json if present."""
import json, os, wave, numpy as np

SR = 48000
rng = np.random.default_rng(11)
DESIGN_DUR = 26.5
TL = json.load(open("timeline.json")) if os.path.exists("timeline.json") else {"total": DESIGN_DUR, "warp": [[0, 0], [DESIGN_DUR, DESIGN_DUR]]}
DUR = TL["total"]

def to_real(d):
    w = TL["warp"]
    for (r0, d0), (r1, d1) in zip(w, w[1:]):
        if d <= d1: return r0 + (r1 - r0) * (d - d0) / (d1 - d0)
    return w[-1][0]

def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def lowpass(x, cut):
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def highpass(x, cut): return x - lowpass(x, cut)
def band(x, lo, hi): return highpass(lowpass(x, hi), lo)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def noise(sec): return rng.standard_normal(int(sec * SR))

# ---- sounds ----
def clap():          # clapperboard: wooden slap = sharp noise crack + short low thump (filtered noise)
    n = int(.35 * SR)
    crack = norm(band(noise(.35), 1200, 9000)) * env_exp(n, .012)
    body = norm(lowpass(noise(.35), 260)) * env_exp(n, .05) * .9
    room = norm(band(noise(.35), 400, 3000)) * env_exp(n, .09) * .15
    return crack + body + room
def whoosh(dur=.4, up=False, bright=1.0):
    n = int(dur * SR); p = np.linspace(0, 1, n)
    e = np.sin(np.pi * p ** (.6 if up else 1.4)) ** 2
    cut = 300 + 3500 * bright * (p if up else np.sin(np.pi * p))
    return norm(highpass(lowpass(noise(dur), cut), 120)) * e
def flick():         # bubble pop-in: tiny paper flick
    n = int(.05 * SR); return norm(band(noise(.05), 1500, 7000)) * env_exp(n, .006)
def thud(strength=1.0):
    n = int(.6 * SR); return (norm(lowpass(noise(.6), 140)) * env_exp(n, .09) + norm(band(noise(.6), 300, 2500)) * env_exp(n, .02) * .3) * strength
def rustle(dur):     # finger rubbing on the microphone
    n = int(dur * SR); am = lowpass(np.abs(rng.standard_normal(n)), 9); am = norm(am) ** 1.5
    crackle = (rng.random(n) > .9993) * rng.standard_normal(n) * 3
    return norm(band(noise(dur), 150, 2500)) * am + band(crackle, 800, 8000) * .5
def steps(t0, t1, rate, heavy):  # list of (time, sound)
    out, t, i = [], t0, 0
    while t < t1:
        n = int(.12 * SR)
        s = norm(lowpass(noise(.12), 220 if heavy else 900)) * env_exp(n, .025 if heavy else .012)
        s += norm(band(noise(.12), 1500, 6000)) * env_exp(n, .004) * (.25 if heavy else .4)
        out.append((t, s * (.8 + .3 * rng.random()))); t += rate * (.85 + .3 * rng.random()); i += 1
    return out
def crunch():        # croissant being snatched: dry crunchy grains
    n = int(.35 * SR); g = (rng.random(n) > .992) * rng.standard_normal(n)
    return band(g * 4 + noise(.35) * .15, 900, 7000) * np.linspace(1, 0, n) ** 1.5
def spray():         # "psst" of a spray bottle: hissing noise with a fast attack
    n = int(.32 * SR); p = np.linspace(0, 1, n)
    return norm(band(noise(.32), 2500, 11000)) * np.minimum(1, p * 30) * (1 - p) ** 1.5
def snip():          # scissors: two tiny metallic-free noise clicks
    n = int(.12 * SR); x = np.zeros(n); c = norm(band(noise(.02), 2000, 9000)) * env_exp(int(.02 * SR), .003)
    x[:len(c)] += c; x[int(.05 * SR):int(.05 * SR) + len(c)] += c * .8; return x
def glitch(dur=.3):
    n = int(dur * SR); gate = np.repeat(rng.random(n // 500 + 1) > .45, 500)[:n]
    return norm(highpass(noise(dur) * gate, 500)) * np.linspace(1, .4, n)
def power_down():    # electric noise collapsing into a low rumble, then nothing
    n = int(.7 * SR); p = np.linspace(0, 1, n)
    return norm(highpass(lowpass(noise(.7), 6000 * (1 - p) ** 3 + 80), 40)) * (1 - p) ** 1.2
def scratch():       # "record scratch" made from noise: band of noise swept up and back down
    dur = .55; n = int(dur * SR); p = np.linspace(0, 1, n)
    centre = 600 + 2600 * np.sin(np.pi * np.clip(p * 1.6, 0, 1)) ** 2
    x = highpass(lowpass(noise(dur), centre * 1.25), centre * .8)
    x = norm(x) * np.minimum(1, p * 40) * (1 - p) ** .7
    return x + norm(lowpass(noise(dur), 200)) * env_exp(n, .06) * .5
def room(dur):       # quiet camera-mic room tone
    return norm(band(noise(dur), 80, 1800)) * .025

# ---- timeline (mirrors video.html) ----
TAKES = [(2.0, "thumb", [2.4, 3.35]), (4.3, "sideways", [4.7, 5.6]), (6.6, "spray", [7.0, 8.05]), (9.0, "forgot", [9.4, 10.45]),
         (11.6, "customer", [12.0, 12.85]), (13.9, "battery", [14.3]), (16.0, "storage", [16.4]), (18.4, "final", [18.8, 20.15, 22.45])]
END = 23.4

L = np.zeros(int(SR * DUR) + SR); R = np.zeros_like(L)
def add(t, sig, gain=1.0, pan=0.0):
    i = int(to_real(t) * SR); sig = sig[: max(0, len(L) - i)] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414

# room tone while the camera "records" (not on the dead-battery black screen or the end card)
for a, b in [(0, 15.3), (16.0, END)]:
    ra, rb = to_real(a), to_real(b); add(a, room(rb - ra) * np.minimum(1, np.minimum(np.arange(int((rb - ra) * SR)) / 2400, (int((rb - ra) * SR) - np.arange(int((rb - ra) * SR))) / 2400)))

add(0.0, whoosh(.35, up=True, bright=1.2), .35)
add(0.7, snip(), .5, .4); add(1.15, snip(), .5, .4)
for t0, kind, lines in TAKES:
    add(t0 - .16, whoosh(.25, up=True), .35)
    add(t0 + .14, clap(), .9)
    add(t0 + .4, whoosh(.3), .3)
    for s in lines: add(s, flick(), .35)
# take 1: finger on the mic
add(2.2, rustle(to_real(4.2) - to_real(2.2)), .35)
# take 4: spray bottle straight into the lens, Frank slams the desk
add(7.75, spray(), .7); add(7.93, spray(), .55)
add(8.05, thud(1.0), .7)
# take 15: customer walks in front of the lens
for t, s in steps(12.3, 12.9, .17, True): add(t, s, .7, .4)
add(12.4, rustle(.5), .25)
# take 23: glitch, power off
add(15.0, glitch(.3), .45)
add(15.25, power_down(), .6)
# take 31: popup, tap on "Abbrechen"
add(16.75, flick(), .5); add(16.75, whoosh(.18, up=True, bright=1.5), .25)
add(17.75, flick(), .6)
# take 47: zoom on the grey REC dot, scratch, despair
add(20.15, whoosh(.3, up=True, bright=1.4), .25)
add(20.98, scratch(), .7)
add(21.0, whoosh(.32, up=True), .35)
add(22.1, whoosh(.3), .3)
add(22.45, thud(1.2), .8)
# end card
add(END, whoosh(.45), .45)
for i in range(8): add(END + .45 + i * .07, flick(), .3, pan=(i % 4 - 1.5) * .3)
add(END + 1.2, whoosh(.3, up=True), .3)

mix = np.stack([L, R], 1)[: int(SR * DUR)]
mix = mix / (np.abs(mix).max() + 1e-9) * .89
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx.wav", DUR, "s")
