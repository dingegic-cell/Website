"""Synthesizes the sound-effect track (no music) timed to video.html. Writes sfx.wav."""
import numpy as np, wave
import json
SR = 48000
TL = json.load(open("timeline.json")); DUR = TL["total"]
def to_real(d):  # design time -> real time (inverse of the warp in timeline.json)
    w = TL["warp"]
    for (r0, d0), (r1, d1) in zip(w, w[1:]):
        if d <= d1: return r0 + (r1 - r0) * (d - d0) / (d1 - d0)
    return w[-1][0]
G0, GSHIFT = 22.5, 4.0   # guarantee scene inserted at 22.5 s; later cues shift by 4 s
rng = np.random.default_rng(7)
L = np.zeros(int(SR * DUR)); R = np.zeros_like(L)

def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def lowpass(x, cut):  # one-pole, cut may be array
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def highpass(x, cut): return x - lowpass(x, cut)
def add(t, sig, gain=1.0, pan=0.0, raw=False):
    if not raw and t >= G0: t += GSHIFT
    if not raw and t >= 25.9: t += 1.5          # price-tag extension of the "made by me" scene
    t = to_real(t)
    i = int(t * SR); sig = sig[: max(0, len(L) - i)] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414

def impact(strength=1.0):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    f = 38 + 70 * np.exp(-tt * 18)                     # pitch drop
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.22)
    crack = highpass(rng.standard_normal(n), 900) * env_exp(n, 0.018) * 0.5
    tail = lowpass(rng.standard_normal(n), 400) * env_exp(n, 0.25) * 0.25
    return (body + crack + tail) * strength

def whoosh(dur=0.45, up=False, bright=1.0):
    n = int(dur * SR); p = np.linspace(0, 1, n)
    e = np.sin(np.pi * p ** (0.6 if up else 1.4)) ** 2
    cut = 300 + 3500 * bright * (p if up else np.sin(np.pi * p))
    x = lowpass(rng.standard_normal(n), cut); x = highpass(x, 120)
    return x / (np.abs(x).max() + 1e-9) * e

def riser(dur=1.0):
    n = int(dur * SR); p = np.linspace(0, 1, n)
    x = highpass(lowpass(rng.standard_normal(n), 200 + 6000 * p ** 2), 200)
    return x / (np.abs(x).max() + 1e-9) * p ** 2.2

def tick():
    n = int(0.06 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2200 * tt) * env_exp(n, 0.006) + np.sin(2 * np.pi * 900 * tt) * env_exp(n, 0.012) * 0.5
            + highpass(rng.standard_normal(n), 3000) * env_exp(n, 0.002) * 0.6)

def shutter():
    n = int(0.16 * SR); x = np.zeros(n)
    for off, g in [(0, 1.0), (int(0.055 * SR), 0.8)]:
        m = int(0.04 * SR)
        c = highpass(rng.standard_normal(m), 1500) * env_exp(m, 0.006) * g
        c += np.sin(2 * np.pi * 1300 * np.arange(m) / SR) * env_exp(m, 0.004) * g * 0.4
        x[off:off + m] += c
    return x

def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 280 + 700 * np.exp(-tt * 45)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.035)

def click():
    n = int(0.03 * SR)
    return highpass(rng.standard_normal(n), 2000) * env_exp(n, 0.003) + np.sin(2 * np.pi * 1600 * np.arange(n) / SR) * env_exp(n, 0.005) * 0.5

def ding():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * tt) * env_exp(n, d) for f, a, d in [(1568, 1, 0.5), (2349, .5, .35), (3136, .3, .25), (4699, .15, .12)])
    x2 = np.zeros(n); off = int(0.11 * SR)
    x2[off:] = sum(a * np.sin(2 * np.pi * f * tt[: n - off]) * env_exp(n - off, d) for f, a, d in [(2093, 1, .6), (3136, .4, .4), (4186, .2, .2)])
    return (x + x2) * np.minimum(1, tt / 0.003) * 0.35

def glitch():
    n = int(0.35 * SR); x = rng.standard_normal(n) * 0.3
    gate = np.repeat(rng.random(n // 600 + 1) > 0.5, 600)[:n]
    return highpass(x * gate, 500) * np.linspace(1, 0, n)

# ---- cue sheet (seconds), matches video.html ----
add(0.03, riser(0.22), 0.35)
add(0.22, impact(1.0), 0.95)                     # STOPP.
add(1.2, whoosh(0.4, bright=0.7), 0.35, -0.3)    # subline
add(1.72, click(), 0.3)
add(2.78, whoosh(0.4), 0.5, 0.4)                 # exit
add(3.05, whoosh(0.35, bright=0.6), 0.3, -0.2)   # Du hast
add(3.45, pop(), 0.6); add(3.48, impact(0.45), 0.5)  # 2 Sekunden
for k in range(5): add(3.9 + k * 0.5, tick(), 0.45 + k * 0.05, (-1) ** k * 0.2)   # countdown
add(4.85, whoosh(0.35, bright=0.6), 0.3, 0.3)
add(5.35, pop(), 0.5)                            # weg.
add(6.2, glitch(), 0.55)
add(6.35, whoosh(0.5, bright=1.2), 0.65, 0.5)    # swipe away
add(7.05, whoosh(0.6, bright=0.4), 0.3, -0.4)    # Außer ...
add(7.8, whoosh(0.35), 0.35, 0.2)
add(8.33, impact(0.6), 0.75)                     # ist richtig gut
add(8.6, whoosh(0.5, up=True, bright=0.8), 0.25)
add(8.6, riser(1.0), 0.45)                       # into showcase
add(9.6, impact(0.5), 0.5)
for k in range(7): add(9.85 + k * 0.55, shutter(), 0.6, (-1) ** k * 0.35)   # camera cuts
add(13.4, whoosh(0.35, bright=0.8), 0.35)
add(13.75, whoosh(0.4), 0.5, -0.4)
for k, t in enumerate([14.2, 15.0, 15.8]):
    add(t - 0.12, whoosh(0.14, up=True), 0.4); add(t + 0.02, impact(0.55 + 0.2 * k), 0.7)
add(16.75, whoosh(0.4, bright=0.6), 0.3, 0.3)
add(17.75, whoosh(0.45), 0.5, 0.4)
add(18.05, whoosh(0.35, bright=0.6), 0.3)
for k in range(4): add(18.7 + k * 0.8, whoosh(0.25, bright=0.9), 0.25, -0.5); add(18.8 + k * 0.8, pop(), 0.55, 0.1)
add(22.25, whoosh(0.45), 0.5, -0.4)
add(22.55, whoosh(0.6, bright=0.4), 0.3)
add(23.25, whoosh(0.35), 0.35, 0.3)
add(23.6, riser(0.6), 0.35)
add(24.2, impact(0.9), 0.9)                      # Hab ich gemacht.
for k in range(5): add(24.35 + k * 0.13, tick(), 0.18)   # render progress
add(24.85, whoosh(0.3, bright=1.1), 0.3, 0.5)
add(25.05, ding(), 0.8)                          # export notification
add(25.95, whoosh(0.45), 0.5, 0.4)
add(26.25, whoosh(0.3, bright=0.6), 0.3, -0.3)
add(26.75, whoosh(0.3, bright=0.6), 0.3, 0.3)
add(27.18, riser(0.14), 0.35); add(27.3, impact(1.0), 0.9)   # Dein Video.
add(28.0, pop(), 0.7)                            # button
add(28.38, pop(), 0.5); add(28.4, ding(), 0.35)            # gold guarantee badge
add(28.9, click(), 0.7); add(28.92, pop(), 0.35)            # tap
add(29.55, whoosh(0.45, bright=0.5), 0.25)

# ---- 24h guarantee scene (absolute times) ----
add(22.55, whoosh(0.5, bright=0.5), 0.35, -0.3, raw=True)          # Und das Beste:
add(22.6, riser(0.55), 0.5, raw=True)
add(23.12, impact(1.1), 1.0, raw=True)                              # stamp
add(23.12, shutter(), 0.5, raw=True)                                # mechanical stamp clack
for k in range(6): add(23.45 + k * 0.5, tick(), 0.32, (-1) ** k * 0.25, raw=True)  # clock
add(23.8, whoosh(0.35), 0.35, 0.3, raw=True)                        # Am selben Tag fertig
add(24.48, riser(0.14), 0.35, raw=True)
add(24.6, impact(0.85), 0.85, raw=True)                             # Sonst Geld zurück
add(24.65, ding(), 0.55, raw=True)
add(25.3, pop(), 0.6, raw=True)                                     # badge
add(26.25, whoosh(0.45), 0.5, 0.4, raw=True)                        # exit

# ---- price tag (absolute times) ----
def register():  # cash-register "ka-ching": drawer clack + bright bell
    n = int(1.2 * SR); x = np.zeros(n)
    c = shutter(); x[:len(c)] += c * 0.8
    d = ding(); off = int(0.07 * SR); x[off:] += d[: n - off] * 1.6
    return x
add(29.45, whoosh(0.4, bright=0.6), 0.3, -0.3, raw=True)            # Und es kostet nur:
add(29.78, riser(0.14), 0.35, raw=True)
add(29.9, impact(0.7), 0.7, raw=True); add(29.92, register(), 0.75, raw=True)   # 4,99 €
add(30.6, pop(), 0.55, raw=True)                                    # Preise ab 4,99 €

# light room reverb (FFT convolution) + master
ir_n = int(0.45 * SR); ir = rng.standard_normal(ir_n) * env_exp(ir_n, 0.09); ir = lowpass(ir, 3000); ir /= np.abs(ir).sum() / 6
def conv(x):
    n = len(x) + ir_n; N = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[: len(x)]
L2, R2 = L + 0.18 * conv(L), R + 0.18 * conv(R)
st = np.stack([L2, R2], 1)
st = np.tanh(st / np.abs(st).max() * 1.3) ; st = st / np.abs(st).max() * 0.89   # gentle limiting, ~-1 dBFS
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok")
