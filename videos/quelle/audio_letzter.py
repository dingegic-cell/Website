# Sound for "Der letzte Mensch": wind, fire crackle, footsteps, tree rise, water, gate, swell. No instruments, no tones.
import json, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
info = json.load(open('timing.json')); D = info['D']; cards = info['hits']; tr1, tr2, tr3, gate, ten, OUT = info['forms']
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(3); t = np.arange(n) / sr
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += g * sig[:j - i]
win = lambda m: np.sin(np.pi * np.arange(m) / m) ** 2
# wind across the whole journey
wind = lp(rng.standard_normal(n), 500); wind /= np.abs(wind).max()
out += wind * (0.10 + 0.05 * np.sin(2 * np.pi * t / 11))
# fire: rumble + crackles during the first ~16 s
fire_env = np.clip(1 - (t - 10) / 6, 0, 1) * np.clip(t / 1.5, 0, 1)
out += lp(rng.standard_normal(n), 180) * 0.5 * fire_env
for _ in range(220):
    tt = rng.uniform(0, 16); m = int(.008 * sr); c = bp(rng.standard_normal(m), 2000, 8000) * np.exp(-np.arange(m) / (.0015 * sr))
    add(c, tt, rng.uniform(.05, .25) * max(0, 1 - max(0, tt - 10) / 6))
# footsteps from man keyframes
kf = info['man']
def manx(tt):
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t0 <= tt < t1: k = (tt - t0) / (t1 - t0); k = 4*k**3 if k < .5 else 1 - (-2*k+2)**3/2; return v0 + (v1 - v0) * k
    return kf[-1][1] if tt >= kf[-1][0] else kf[0][1]
prev = manx(0); acc = 0
for tt in np.arange(0, D, 1 / 60):
    x = manx(tt); acc += abs(x - prev); prev = x
    if acc > 60 and x < 3000:
        acc = 0; m = int(.06 * sr); st = lp(rng.standard_normal(m), 900) * np.exp(-np.arange(m) / (.012 * sr))
        add(st, tt, .5)
# tree rising: long soft whoosh + leaf rustle
for tt in (tr1, tr2, tr3):
    m = int(2.2 * sr); add(bp(rng.standard_normal(m), 300, 2500) * win(m), tt - .3, .4)
    m = int(1.6 * sr); add(bp(rng.standard_normal(m), 3000, 9000) * win(m) * np.abs(lp(rng.standard_normal(m), 12)) * 4, tt + .4, .25)
# gate opening: deep rumble then bright airy swell
m = int(3.5 * sr); add(lp(rng.standard_normal(m), 120) * win(m), gate, 1.4)
m = int(6 * sr); add((bp(rng.standard_normal(m), 2500, 11000) + .5 * bp(rng.standard_normal(m), 200, 900)) * win(m), gate + 1.5, .45)
# x10: ten soft air pops
for k in range(10):
    mm = int(.25 * sr); add(bp(rng.standard_normal(mm), 600, 4000) * win(mm), ten - .2 + .22 * k, .3)
# outro breath
m = int(4 * sr); add(bp(rng.standard_normal(m), 1500, 7000) * win(m), OUT + .5, .25)
ir_len = int(2.2 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.6); ir[0] = 0; ir *= 0.02
mix = out + fftconvolve(out, ir)[:n]
mix *= np.clip((D - t) / 1.2, 0, 1) * np.clip(t / .8, 0, 1)
mix /= np.abs(mix).max() / 0.8
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
