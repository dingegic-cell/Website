"""Noise-only sound effects for "24 Stunden – Teil 2" (no sine waves, nothing tonal or instrument-like).
Times are design times from video.html, warped by timeline.json if present."""
import json, os, wave, numpy as np
SR = 48000
rng = np.random.default_rng(9)
DESIGN_DUR = 32.0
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
def flick(): n = int(.05 * SR); return norm(band(noise(.05), 1500, 7000)) * env_exp(n, .006)
def tick(): n = int(.03 * SR); return norm(band(noise(.03), 2500, 8000)) * env_exp(n, .003)
def rewind(dur):  # tape rewinding: gated, chattering band noise
    n = int(dur * SR); gate = np.repeat(rng.random(n // 300 + 1) > .35, 300)[:n]
    return fades(norm(band(noise(dur), 900, 6000)) * (.5 + .5 * gate), .05)
def rustle(dur):
    n = int(dur * SR); am = norm(lowpass(np.abs(rng.standard_normal(n)), 12)) ** 1.5
    return norm(band(noise(dur), 300, 4000)) * am
def vibrate(dur): # phone buzzing on wood: rattling low noise bursts
    n = int(dur * SR); gate = np.repeat(rng.random(n // 220 + 1) > .4, 220)[:n]
    return fades(norm(band(noise(dur), 70, 400)) * gate, .02)
def slap(): # dough hitting the table
    n = int(.4 * SR); return norm(band(noise(.4), 150, 2500)) * env_exp(n, .025) + norm(lowpass(noise(.4), 120)) * env_exp(n, .08) * .8
def puff(): n = int(1.2 * SR); p = np.linspace(0, 1, n); return norm(band(noise(1.2), 400, 5000)) * np.minimum(1, p * 25) * (1 - p) ** 2
def crackle(dur, density=.9985):
    n = int(dur * SR); g = (rng.random(n) > density) * rng.standard_normal(n) * 4
    return fades(band(g, 700, 9000) + norm(lowpass(noise(dur), 300)) * .2, .1)
def crowd(dur):
    n = int(dur * SR); x = np.zeros(n)
    for v in range(10):
        lo = 250 + rng.random() * 300; am = np.clip(lowpass(rng.standard_normal(n), 4 + rng.random() * 4) * 3, 0, None)
        x += norm(band(noise(dur), lo, lo + 900)) * am * (.5 + rng.random() * .5)
    return fades(norm(x), .4)
def engine(dur): n = int(dur * SR); return fades(norm(lowpass(noise(dur), 90)) * (.6 + .4 * norm(lowpass(rng.standard_normal(n), 6))), .3)
def skid(): # tyres on asphalt: band noise sweeping down
    dur = .55; n = int(dur * SR); p = np.linspace(0, 1, n); c = 3500 - 2200 * p
    return norm(highpass(lowpass(noise(dur), c * 1.3), c * .7)) * np.minimum(1, p * 15) * (1 - p) ** .8
def door(): n = int(.5 * SR); return norm(lowpass(noise(.5), 200)) * env_exp(n, .05) + norm(band(noise(.5), 1000, 5000)) * env_exp(n, .006) * .5
def heel(): n = int(.12 * SR); return norm(band(noise(.12), 1200, 6000)) * env_exp(n, .006) + norm(lowpass(noise(.12), 300)) * env_exp(n, .02) * .4
def riser(dur): n = int(dur * SR); p = np.linspace(0, 1, n); return norm(highpass(lowpass(noise(dur), 200 + 7000 * p ** 2), 200)) * p ** 2.2

L = np.zeros(int(SR * DUR) + SR); R = np.zeros_like(L)
def add(t, sig, gain=1.0, pan=0.0):
    i = int(to_real(t) * SR); sig = sig[: max(0, len(L) - i)] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414

for c in [3.8, 6.4, 8.4, 11.0, 18.0, 22.0, 25.0]: add(c - .05, whoosh(.3), .3)
add(0.0, hit(), .9)                                                     # hook
add(3.0, rewind(span(3.0, 3.8)), .55)                                    # tape rewind
add(3.8, rustle(span(3.8, 6.4)), .25)                                    # Luca's shaky phone
for i in range(38): add(7.4 + .7 * (i / 37) ** .6, tick(), .35)          # mamma_luca ×38
add(8.7, vibrate(.4), .8); add(9.25, vibrate(.35), .8)                   # comment buzz on the table
add(11.0, crackle(span(11.0, 18.0)), .3, .4)                             # oven fire
add(11.27, slap(), 1.0); add(11.3, thump(), .7); add(11.32, puff(), .5)  # dough slam + flour
t = 11.9
while t < 16.0: add(t + .3, thump(), .4); add(t + .3, slap(), .25); t += 1 / 1.6   # kneading
add(16.15, whoosh(.3, up=True), .5); add(16.45, hit(), 1.0); add(16.45, slap(), .7)  # rolling pin
add(17.4, riser(.6), .35); add(18.0, hit(), .7)
for i in range(4): add(18.9 + i * .65, flick(), .55, (i % 2 - .5) * .5)
add(20.0, crowd(span(20.0, 29.0)) * np.linspace(.3, 1, int(span(20.0, 29.0) * SR)), .5)
add(22.0, hit(), .6); add(22.6, thump(), .6); add(23.4, thump(), .7)
add(24.9, engine(span(24.9, 26.4)), .55, -.4); add(25.05, skid(), .6, -.2)
add(26.2, door(), .9)
for i in range(7): add(26.5 + i * .27, heel(), .5, .2)
add(29.0, hit(), .9); add(29.5, whoosh(.45), .4)

mix = np.stack([L, R], 1)[: int(SR * DUR)]
mix = mix / (np.abs(mix).max() + 1e-9) * .89
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx.wav", DUR, "s")
