"""Noise-only sound effects for "Zwei Läden" (no sine waves, nothing tonal or instrument-like).
Times are design times from video.html, warped by timeline.json if present."""
import json, os, wave, numpy as np
SR = 48000
rng = np.random.default_rng(33)
DESIGN_DUR = 21.0
TL = json.load(open("timeline.json")) if os.path.exists("timeline.json") else {"total": DESIGN_DUR, "warp": [[0, 0], [DESIGN_DUR, DESIGN_DUR]]}
DUR = TL["total"]
def to_real(d):
    w = TL["warp"]
    for (r0, d0), (r1, d1) in zip(w, w[1:]):
        if d <= d1: return r0 + (r1 - r0) * (d - d0) / (d1 - d0)
    return w[-1][0]
def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def lowpass(x, cut):
    cut = np.broadcast_to(np.asarray(cut, float), x.shape); a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def highpass(x, cut): return x - lowpass(x, cut)
def band(x, lo, hi): return highpass(lowpass(x, hi), lo)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def noise(sec): return rng.standard_normal(int(sec * SR))
def fades(x, f=.05):
    n = int(f * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
def span(a, b): return to_real(b) - to_real(a)

def hit(): n = int(1.2 * SR); return norm(lowpass(noise(1.2), 120)) * env_exp(n, .25) + norm(band(noise(1.2), 300, 3000)) * env_exp(n, .03) * .35
def thump(): n = int(.3 * SR); return norm(lowpass(noise(.3), 110)) * env_exp(n, .06)
def whoosh(dur=.4, up=False):
    n = int(dur * SR); p = np.linspace(0, 1, n); e = np.sin(np.pi * p ** (.6 if up else 1.4)) ** 2
    return norm(highpass(lowpass(noise(dur), 300 + 3500 * (p if up else np.sin(np.pi * p))), 120)) * e
def latch(): # briefcase locks: two dry clacks
    x = np.zeros(int(.25 * SR)); c = norm(band(noise(.03), 800, 6000)) * env_exp(int(.03 * SR), .004)
    x[:len(c)] += c; i = int(.09 * SR); x[i:i + len(c)] += c * .9; return x
def paper(dur): n = int(dur * SR); am = norm(lowpass(np.abs(rng.standard_normal(n)), 14)) ** 1.4; return norm(band(noise(dur), 900, 7000)) * am
def wind(dur): n = int(dur * SR); return fades(norm(band(noise(dur), 60, 600)) * (.6 + .4 * norm(lowpass(rng.standard_normal(n), 1.5))), .3)
def crowd(dur):
    n = int(dur * SR); x = np.zeros(n)
    for v in range(10):
        lo = 250 + rng.random() * 300; am = np.clip(lowpass(rng.standard_normal(n), 4 + rng.random() * 4) * 3, 0, None)
        x += norm(band(noise(dur), lo, lo + 900)) * am * (.5 + rng.random() * .5)
    return fades(norm(x), .4)
def shuffle(dur): # many feet stepping aside
    n = int(dur * SR); g = (rng.random(n) > .9985) * rng.standard_normal(n) * 3; return fades(band(g, 200, 3000) + norm(band(noise(dur), 200, 1500)) * .1, .1)
def step(): n = int(.15 * SR); return norm(lowpass(noise(.15), 400)) * env_exp(n, .02) + norm(band(noise(.15), 1500, 5000)) * env_exp(n, .004) * .3
def tok(): n = int(.12 * SR); return norm(band(noise(.12), 300, 2500)) * env_exp(n, .012)   # rolling pin tapping a palm
def slap(): n = int(.4 * SR); return norm(band(noise(.4), 150, 2500)) * env_exp(n, .025) + norm(lowpass(noise(.4), 120)) * env_exp(n, .08) * .8
def crackle(dur, density=.9985):
    n = int(dur * SR); g = (rng.random(n) > density) * rng.standard_normal(n) * 4
    return fades(band(g, 700, 9000) + norm(lowpass(noise(dur), 300)) * .2, .1)
def cloth(): n = int(.6 * SR); p = np.linspace(0, 1, n); return norm(band(noise(.6), 200, 3000)) * np.sin(np.pi * p) ** 2
def flick(): n = int(.05 * SR); return norm(band(noise(.05), 1500, 7000)) * env_exp(n, .006)
def neon_on(dur): # electric crackle bursts of a neon sign starting
    n = int(dur * SR); gate = np.repeat(rng.random(n // 900 + 1) > .5, 900)[:n]
    return fades(norm(band(noise(dur), 1500, 9000)) * gate * np.linspace(1, .3, n), .02)

L = np.zeros(int(SR * DUR) + SR); R = np.zeros_like(L)
def add(t, sig, gain=1.0, pan=0.0):
    i = int(to_real(t) * SR); sig = sig[: max(0, len(L) - i)] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414

def stamp(): n = int(.35 * SR); return norm(lowpass(noise(.35), 250)) * env_exp(n, .04) + norm(band(noise(.35), 800, 4000)) * env_exp(n, .008) * .5
def knock(): n = int(.25 * SR); return norm(lowpass(noise(.25), 300)) * env_exp(n, .03) + norm(band(noise(.25), 600, 2500)) * env_exp(n, .006) * .4
def shutter(): # phone camera: two dry clicks
    a = np.zeros(int(.2 * SR)); c = norm(band(noise(.02), 1500, 8000)) * env_exp(int(.02 * SR), .003)
    a[:len(c)] += c; a[int(.07 * SR):int(.07 * SR) + len(c)] += c * .7; return a
def sizzle(dur): return fades(crackle(dur, .997) * .7 + norm(band(noise(dur), 3000, 9000)) * .12, .2)
def tick(): n = int(.04 * SR); return norm(band(noise(.04), 2000, 6000)) * env_exp(n, .004) + norm(band(noise(.04), 400, 1200)) * env_exp(n, .008) * .4
def rain(dur): return fades(norm(band(noise(dur), 1500, 9000)) * .5 + crackle(dur, .996) * .3, .4)

add(0.0, hit(), .6); add(0.0, crowd(span(0, 3.0)), .18)
add(0.1, whoosh(.3), .35)
add(1.4, hit(), 1.0)                                                      # "Einer ist pleite."
add(2.95, whoosh(.35), .4)
add(3.25, shutter(), 1.0, -.2)                                            # A takes a photo
add(3.3, whoosh(.4), .3)
add(3.45, sizzle(span(3.45, 8.0)), .45, .25)                              # B's video: oven / cheese
for t in [4.4, 5.6, 7.0]: add(t, flick(), .6, -.4)                       # A: three lonely likes
for i in range(40): add(3.9 + i * (.11 - i * .0015), flick(), .3, .3 + (i % 2) * .2)   # B: likes flooding in
add(8.0, whoosh(.4), .4)
add(8.0, crowd(span(8.0, 12.0)), .4, .35)                                 # queue at B
add(8.6, rain(span(8.6, 12.0)), .3, -.35)                                 # drizzle at A
add(11.0, stamp(), .9, -.3)                                               # ZU sign
add(12.0, whoosh(.6), .5); add(12.4, thump(), .5)                         # halves slide apart
add(14.4, whoosh(.35), .4)
for i in range(11): add(14.6 + i * .13, tick(), .6)                       # 0:00 -> 0:10
add(15.9, hit(), 1.0)
add(17.2, whoosh(.45), .4); add(17.9, hit(), .8); add(18.5, whoosh(.35), .35); add(18.55, thump(), .4); add(19.3, flick(), .5)

mix = np.stack([L, R], 1)[: int(SR * DUR)]
mix = mix / (np.abs(mix).max() + 1e-9) * .89
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx.wav", DUR, "s")
