# Engel/Amin sound: no music, no tones. Airy rising whooshes, soft light swell, sparkles, CTA pop.
import json, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
info = json.load(open('timing.json')); D = info['D']
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(27); t = np.arange(n) / sr
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += g * sig[:j - i]
win = lambda m: np.sin(np.pi * np.arange(m) / m) ** 2
def click(tau, lo, hi, L=.04): m = int(L * sr); return bp(rng.standard_normal(m), lo, hi) * np.exp(-np.arange(m) / (tau * sr))
def sparkle(L, dens=.08, tau=.15): m = int(L * sr); return bp(rng.standard_normal(m), 5000, 12000) * np.exp(-np.arange(m) / (tau * sr)) * (rng.random(m) < dens)
out += lp(rng.standard_normal(n), 220) * 0.035
add(click(.06, 40, 220, .35), 0.0, 1.6); m = int(.6 * sr); add(bp(rng.standard_normal(m), 1500, 9000) * win(m), 0.0, .3)
add(click(.04, 50, 250, .25), .8, .8)
hits = info['hits']
for k, h in enumerate(hits):
    if k == 3:  # angel light descends: long airy swell
        m = int(1.6 * sr); x = bp(rng.standard_normal(m), 800, 9000) * np.linspace(0, 1, m) ** 1.5
        add(x * np.hanning(m) ** .3, h - .2, .55); continue
    if k == len(hits) - 1:  # CTA pop
        add(click(.05, 50, 260, .3), h, 1.4); add(sparkle(.6), h + .02, 1.0); continue
    m = int(.6 * sr); x = bp(rng.standard_normal(m), 600, 7000) * win(m)
    add(x, h - .1, .4 if k < 3 else .35); add(sparkle(.4, .05, .1), h + .3, .7)
    if k >= 4: add(click(.003, 2000, 8000, .02), h + .78, .7); add(click(.012, 200, 900, .06), h + .79, .9)
F = info['forms'][0]
add(click(.08, 40, 200, .5), F, 1.8); m = int(1.6 * sr); add(bp(rng.standard_normal(m), 1500, 11000) * np.exp(-np.arange(m) / (.45 * sr)), F, .5)
add(sparkle(1.4, .1, .35), F + .05, 1.5)
ir_len = int(1.8 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.4); ir[0] = 0; ir *= 0.025
mix = out + fftconvolve(out, ir)[:n]
mix *= np.clip((D - t) / .6, 0, 1)
mix /= np.abs(mix).max() / 0.85
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
