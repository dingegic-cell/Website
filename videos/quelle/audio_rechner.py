# Lohn-Rechner sound: soft room tone, key clicks, '=' thunk, counter ticks, airy whooshes. No music, no tones.
import json, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
info = json.load(open('timing.json')); D = info['D']
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(9); t = np.arange(n) / sr
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += g * sig[:j - i]
win = lambda m: np.sin(np.pi * np.arange(m) / m) ** 2
def click(tau, lo, hi, L=.03):
    m = int(L * sr); return bp(rng.standard_normal(m), lo, hi) * np.exp(-np.arange(m) / (tau * sr))
out += lp(rng.standard_normal(n), 250) * 0.04
for k in info['keys']: add(click(.004, 1200, 6000), k, .5); add(click(.01, 150, 600, .05), k + .005, .6)
for eq, cd, cnt in info['eqs']:
    add(click(.02, 80, 400, .12), eq, 1.2); add(click(.006, 800, 4000), eq, .5)
    if cnt:
        steps = min(cnt, 40); prev = -1
        for s in range(steps + 1):
            k = s / steps; tt = eq + cd * (1 - (1 - k) ** (1 / 3))
            if tt - prev > .03: add(click(.002, 2500, 9000, .01), tt, .25); prev = tt
        m = int(1.0 * sr); add(bp(rng.standard_normal(m), 2000, 9000) * win(m), eq + cd - .1, .22)
    else:
        m = int(1.0 * sr); add(bp(rng.standard_normal(m), 2000, 9000) * win(m), eq, .2)
for h in info['hits'] + info['forms']:
    m = int(1.3 * sr); add(bp(rng.standard_normal(m), 300, 3000) * win(m), h - .3, .3)
ir_len = int(1.5 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.35); ir[0] = 0; ir *= 0.02
mix = out + fftconvolve(out, ir)[:n]
mix *= np.clip((D - t) / 1.2, 0, 1) * np.clip(t / .6, 0, 1)
mix /= np.abs(mix).max() / 0.8
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
