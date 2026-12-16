"""Noise-only sound effects for "24 Stunden" (no sine waves, nothing tonal or instrument-like).
Times are design times from video.html, warped by timeline.json if present."""
import json, os, wave, numpy as np
SR = 48000
rng = np.random.default_rng(5)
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
    cut = np.broadcast_to(np.asarray(cut, float), x.shape); a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def highpass(x, cut): return x - lowpass(x, cut)
def band(x, lo, hi): return highpass(lowpass(x, hi), lo)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def noise(sec): return rng.standard_normal(int(sec * SR))
def fades(x, f=.05):
    n = int(f * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x

def tick(): n = int(.04 * SR); return norm(band(noise(.04), 1800, 7000)) * env_exp(n, .004)
def thump(): n = int(.3 * SR); return norm(lowpass(noise(.3), 90)) * env_exp(n, .06)
def heartbeat(): x = np.zeros(int(.5 * SR)); a = thump(); x[:len(a)] += a; i = int(.17 * SR); x[i:i + len(a)] += a[: len(x) - i] * .7; return x
def hit(): n = int(1.2 * SR); return norm(lowpass(noise(1.2), 120)) * env_exp(n, .25) + norm(band(noise(1.2), 300, 3000)) * env_exp(n, .03) * .35
def whoosh(dur=.4, up=False):
    n = int(dur * SR); p = np.linspace(0, 1, n); e = np.sin(np.pi * p ** (.6 if up else 1.4)) ** 2
    return norm(highpass(lowpass(noise(dur), 300 + 3500 * (p if up else np.sin(np.pi * p))), 120)) * e
def wind(dur):
    n = int(dur * SR); am = .6 + .4 * norm(lowpass(rng.standard_normal(n), 1.5))
    return fades(norm(band(noise(dur), 60, 700)) * am, .3)
def crackle(dur, density=.9994):
    n = int(dur * SR); g = (rng.random(n) > density) * rng.standard_normal(n) * 4
    return fades(band(g, 700, 9000) + norm(lowpass(noise(dur), 300)) * .15, .1)
def rustle(dur):
    n = int(dur * SR); am = norm(lowpass(np.abs(rng.standard_normal(n)), 12)) ** 1.5
    return norm(band(noise(dur), 800, 6000)) * am
def hiss(dur): n = int(dur * SR); p = np.linspace(0, 1, n); return norm(band(noise(dur), 2500, 9000)) * np.minimum(1, p * 20) * (1 - p) ** 2
def flick(): n = int(.05 * SR); return norm(band(noise(.05), 1500, 7000)) * env_exp(n, .006)
def crowd(dur):  # murmur: many band-limited noise "voices" with syllable-rate envelopes (no pitch)
    n = int(dur * SR); x = np.zeros(n)
    for v in range(10):
        lo = 250 + rng.random() * 300; am = np.clip(lowpass(rng.standard_normal(n), 4 + rng.random() * 4) * 3, 0, None)
        x += norm(band(noise(dur), lo, lo + 900)) * am * (.5 + rng.random() * .5)
    return fades(norm(x), .4)
def riser(dur): n = int(dur * SR); p = np.linspace(0, 1, n); return norm(highpass(lowpass(noise(dur), 200 + 7000 * p ** 2), 200)) * p ** 2.2

L = np.zeros(int(SR * DUR) + SR); R = np.zeros_like(L)
def add(t, sig, gain=1.0, pan=0.0):
    i = int(to_real(t) * SR); sig = sig[: max(0, len(L) - i)] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414
def add_real(r, sig, gain=1.0):
    i = int(r * SR); sig = sig[: max(0, len(L) - i)] * gain; L[i:i + len(sig)] += sig; R[i:i + len(sig)] += sig
def span(a, b): return to_real(b) - to_real(a)

CUTS = [3.0, 5.8, 8.4, 11.0, 14.6, 18.2, 21.6, 24.0]
# ambience per scene
add(0.0, wind(span(0, 3.0)), .35); add(0.0, crackle(span(0, 3.0), .9997), .25, -.3)     # street wind + neon crackle
add(3.0, wind(span(3.0, 5.8)) * .5, .25); add(3.0, crackle(span(3.0, 5.8), .9997), .15)  # empty room, candles
add(5.8, rustle(.6), .45); add(6.6, thump(), .8); add(6.6, flick(), .5)                     # paper, stamp
add(8.4, crackle(span(8.4, 9.6), .997), .55); add(9.5, hiss(1.4), .4)                       # fire, dies with a hiss
add(11.2, flick(), .5); add(12.2, whoosh(.3, up=True), .3)                                   # tap, published
add(14.6, wind(span(14.6, 17.6)) * .6, .3)
add(17.8, crowd(span(17.8, 24.0)) * np.linspace(.2, 1, int(span(17.8, 24.0) * SR)), .55)    # crowd fades in from black
for i in range(5): add(22.1 + i * .32, flick(), .5, (i % 2 - .5) * .5)
add(21.6, hit(), .7); add(21.0, riser(.6), .35)
for c in CUTS: add(c - .05, whoosh(.3), .3)
add(18.2, hit(), .9); add(24.0, hit(), .8)
# clock ticks (timer seconds), faster in the time-lapse, heartbeat in the last ten seconds
for a, b, step in [(0, 3.0, 1.0), (3.0, 5.8, 1.0), (5.8, 8.4, 1.0), (8.4, 11.0, 1.0), (11.0, 14.6, 1.0)]:
    r, rb = to_real(a) + .2, to_real(b) - .1
    while r < rb: add_real(r, tick(), .45); r += step
t, step = 14.6, .5
while t < 16.0: add(t, tick(), .5); t += step; step = max(.08, step * .8)
for i in range(10): add(16.0 + i * .16, tick(), .75); add(16.0 + i * .16, thump(), .35 + .05 * i)
for i in range(3): add(16.0 + i * .55, heartbeat(), .7)

mix = np.stack([L, R], 1)[: int(SR * DUR)]
mix = mix / (np.abs(mix).max() + 1e-9) * .89
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx.wav", DUR, "s")
