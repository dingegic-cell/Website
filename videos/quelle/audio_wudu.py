# Wudu video sound: room tone, running water per step, soft drops, airy swell. No music, no tones.
import json, numpy as np, wave
from scipy.signal import butter, sosfilt
info = json.load(open('timing.json')); D = info['D']; steps = info['hits']; FIN1, FIN2, OUT = info['forms']
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(7); t = np.arange(n) / sr
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += g * sig[:j - i]
def env(L, a, r):
    m = int(L * sr); e = np.ones(m); ai, ri = int(a * sr), int(r * sr)
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] = np.linspace(1, 0, ri); return e
# room tone
out += lp(rng.standard_normal(n), 300) * 0.05
WASH = 3.7
for k, s in enumerate(steps):
    # soft airy whoosh at step start
    m = int(1.2 * sr); w = bp(rng.standard_normal(m), 400, 3000) * np.sin(np.pi * np.arange(m) / m) ** 2
    add(w, s - .3, .25)
    # running water: band noise with fast random amplitude flutter
    L = WASH + .6 - .8; m = int(L * sr)
    flutter = np.abs(lp(rng.standard_normal(m), 25)); flutter /= flutter.max()
    water = bp(rng.standard_normal(m), 700, 5500) * (0.45 + 0.8 * flutter)
    water += bp(rng.standard_normal(m), 150, 700) * 0.35
    add(water * env(L, .35, .6), s + .8, .55 if k != 3 else .25)
    # droplets landing in the basin
    for _ in range(40 if k != 3 else 12):
        tt = s + .9 + rng.uniform(0, L); dl = int(.02 * sr)
        d = bp(rng.standard_normal(dl), 1500, 6000) * np.exp(-np.arange(dl) / (.004 * sr))
        add(d, tt, rng.uniform(.1, .3))
    # washed: soft breath of air (no tone)
    m = int(1.6 * sr); b = bp(rng.standard_normal(m), 3000, 9000) * np.sin(np.pi * np.arange(m) / m) ** 2
    add(b, s + WASH, .12)
# purity swell
for t0, L, g in [(FIN1, 4.0, .35), (OUT + .5, 3.0, .2)]:
    m = int(L * sr); x = bp(rng.standard_normal(m), 2000, 10000) + bp(rng.standard_normal(m), 200, 800) * .5
    add(x * np.sin(np.pi * np.arange(m) / m) ** 2, t0, g)
# reverb
ir_len = int(1.8 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.45); ir[0] = 0; ir *= 0.025
from scipy.signal import fftconvolve
mix = out + fftconvolve(out, ir)[:n]
mix *= np.clip((D - t) / 1.2, 0, 1) * np.clip(t / 1.0, 0, 1)
mix /= np.abs(mix).max() / 0.8
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
