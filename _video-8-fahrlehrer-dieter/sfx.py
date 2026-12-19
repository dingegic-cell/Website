"""Noise-only sound effects for "Fahrlehrer Dieter" (no sine waves, nothing tonal or instrument-like).
Times are design times from video.html, warped by timeline.json if present."""
import json, os, wave, numpy as np
SR = 48000
rng = np.random.default_rng(21)
DESIGN_DUR = 40.0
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

def rumble(dur): # car interior road noise
    n = int(dur * SR); return fades(norm(lowpass(noise(dur), 160)) * (.8 + .2 * norm(lowpass(rng.standard_normal(n), 3))) + norm(band(noise(dur), 400, 1500)) * .15, .25)
def plastic(): # hollow plastic cone falling over
    n = int(.5 * SR); return norm(band(noise(.5), 250, 1800)) * env_exp(n, .04) + norm(lowpass(noise(.5), 200)) * env_exp(n, .07) * .6
def stamp(): n = int(.35 * SR); return norm(lowpass(noise(.35), 250)) * env_exp(n, .04) + norm(band(noise(.35), 800, 4000)) * env_exp(n, .008) * .5
def vibrate(dur): # phone buzzing on wood: amplitude-gated low noise
    n = int(dur * SR); g = (np.sin(np.arange(n) / SR * 2 * np.pi * 26) > 0).astype(float); return fades(norm(band(noise(dur), 90, 400)) * lowpass(g, 200), .02)
def knock(): n = int(.25 * SR); return norm(lowpass(noise(.25), 300)) * env_exp(n, .03) + norm(band(noise(.25), 600, 2500)) * env_exp(n, .006) * .4
def door_open(): n = int(.9 * SR); p = np.linspace(0, 1, n); return norm(band(noise(.9), 80, 900)) * np.sin(np.pi * p) ** 1.5
def murmur(dur): return crowd(dur)

for c in [3.0, 8.0, 11.5, 15.0, 18.0, 22.0, 30.0, 33.0]: add(c - .05, whoosh(.3), .3)
add(0.0, hit(), .7); add(0.0, wind(span(0, 3.0)), .35)
add(0.9, hit(), .9)                                                        # "0"
for i in range(8): add(0.95 + i * .08, flick(), .25)                          # counter rolling down
for t in [3.4, 4.6, 5.8]: add(t, flick(), .7); add(t, thump(), .25)          # messages pop in
add(3.0, wind(span(3.0, 8.0)), .2)
add(8.0, wind(span(8.0, 11.5)), .25)                                        # empty room
for k in range(int(span(8.0, 11.5))): add(8.2 + k, tok(), .25)               # clock
add(10.0, cloth(), .25)
add(11.5, rumble(span(11.5, 15.0)), .55)
add(14.2, whoosh(.5), .35); add(14.5, plastic(), .9, .3)                    # cone tips over
for t in [15.3, 15.7, 16.1]: add(t, stamp(), 1.0)
add(15.0, paper(.6), .4)
add(18.0, wind(span(18.0, 22.0)), .18)
add(18.4, vibrate(.4), .8)
for i in range(6): add(18.9 + i * .28, flick(), .2)
add(22.2, hit(), .7); add(23.6, whoosh(.35), .5)
add(25.0, hit(), .7); add(25.0, crowd(span(25.0, 26.6)), .5)
add(26.6, whoosh(.35), .5); add(26.65, thump(), .6)
add(28.0, hit(), .8); add(28.6, thump(), .5)
for i in range(22): add(30.2 + i * (.09 if i < 12 else .06), flick(), .35, (i % 2 - .5) * .5)   # signups flooding in
add(32.4, plastic(), .6, .4)                                                # Kegel raus
for t in [33.0, 33.35, 33.7]: add(t, knock(), 1.0)
add(33.9, door_open(), .7); add(34.0, crowd(span(34.0, 37.0)), .35); add(34.0, wind(span(34.0, 37.0)), .25)
add(37.0, hit(), 1.0); add(37.5, whoosh(.45), .4)

mix = np.stack([L, R], 1)[: int(SR * DUR)]
mix = mix / (np.abs(mix).max() + 1e-9) * .89
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx.wav", DUR, "s")
