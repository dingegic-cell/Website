"""Synthesized sound effects (shared by the videos)."""
import numpy as np
SR = 48000
rng = np.random.default_rng(7)

def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def lowpass(x, cut):  # one-pole, cut may be array
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    a = np.exp(-2 * np.pi * cut / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def highpass(x, cut): return x - lowpass(x, cut)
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

