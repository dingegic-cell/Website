# Freitag checklist sound: no music, no tones. Whoosh per item, satisfying check tick + sparkle, finale burst.
import json, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
info = json.load(open('timing.json')); D = info['D']
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(12); t = np.arange(n) / sr
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += g * sig[:j - i]
win = lambda m: np.sin(np.pi * np.arange(m) / m) ** 2
def click(tau, lo, hi, L=.04): m = int(L * sr); return bp(rng.standard_normal(m), lo, hi) * np.exp(-np.arange(m) / (tau * sr))
out += lp(rng.standard_normal(n), 220) * 0.035
# hook impact
add(click(.06, 40, 220, .35), 0.0, 1.6); m = int(.6 * sr); add(bp(rng.standard_normal(m), 1500, 9000) * win(m), 0.0, .3)
for h in info['hits']:
    m = int(.55 * sr); x = bp(rng.standard_normal(m), 400, 5000) * np.linspace(0, 1, m) ** 2 * np.exp(-np.linspace(0, 3, m)[::-1] * 0)
    add(x * win(m), h - .35, .45); add(click(.03, 60, 300, .2), h, .9)
for c in info['checks']:
    add(click(.003, 2000, 8000, .02), c, .8); add(click(.012, 200, 900, .06), c + .004, 1.0)
    m = int(.5 * sr); sp = bp(rng.standard_normal(m), 5000, 12000) * np.exp(-np.arange(m) / (.12 * sr)) * (rng.random(m) < .08)
    add(sp, c + .05, 1.2)
F = info['forms'][0]
add(click(.08, 40, 200, .5), F, 1.8); m = int(1.4 * sr); add(bp(rng.standard_normal(m), 1500, 11000) * np.exp(-np.arange(m) / (.4 * sr)), F, .5)
m = int(1.2 * sr); add(bp(rng.standard_normal(m), 5000, 12000) * np.exp(-np.arange(m) / (.3 * sr)) * (rng.random(m) < .1), F + .05, 1.5)
ir_len = int(1.4 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.3); ir[0] = 0; ir *= 0.02
mix = out + fftconvolve(out, ir)[:n]
mix *= np.clip((D - t) / .6, 0, 1)
mix /= np.abs(mix).max() / 0.85
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
