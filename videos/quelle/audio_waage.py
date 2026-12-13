import json, numpy as np, wave
info = json.load(open('timing.json')); D = info['D']; lands = info['hits']
forms = [2.3, 7.3]
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(3)
t = np.arange(n) / sr
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if i < n: out[i:j] += g * sig[:j - i]
def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = a * acc + (1 - a) * x[i]; y[i] = acc
    return y

# airy "float" whoosh while the orb drifts down (light)
for f0, l0 in zip(forms, lands):
    L = l0 - f0; m = int(L * sr); tt = np.arange(m) / sr
    x = rng.standard_normal(m); hp = x - lowpass(x, 0.9)      # airy highpassed noise
    env = np.sin(np.pi * np.clip(tt / L, 0, 1)) ** 2
    add(hp * env * 0.12, f0)
    # soft glassy sparkle at birth
    tb = np.arange(int(0.6 * sr)) / sr
    add((np.sin(2*np.pi*1760*tb) + .5*np.sin(2*np.pi*2637*tb)) * np.exp(-tb/0.18) * 0.06, f0)

# heavy impact: deep thud + metallic chain clink
for k, l in enumerate(lands):
    td = np.arange(int(1.4 * sr)) / sr
    f = 70 - 30 * (1 - np.exp(-td / 0.15)) - 8 * k
    thud = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-td / (0.35 + 0.15 * k))
    add(thud, l, 0.9 + 0.2 * k)
    click = lowpass(rng.standard_normal(int(0.08 * sr)), 0.6) * np.exp(-np.arange(int(0.08*sr)) / sr / 0.015)
    add(click, l, 1.2)
    tc = np.arange(int(0.9 * sr)) / sr
    clink = sum(np.sin(2*np.pi*fr*tc) * np.exp(-tc/dc) for fr, dc in [(2210, .25), (3470, .18), (5120, .1)])
    add(clink * 0.05, l + 0.03); add(clink * 0.03, l + 0.16)


# transition: soft rising air + gentle glass shimmer
T0 = 13.0; m = int(2.2 * sr); tt = np.arange(m) / sr
x = rng.standard_normal(m); hp = x - lowpass(x, 0.85)
add(hp * np.sin(np.pi * np.clip(tt / 2.2, 0, 1)) ** 2 * 0.22, T0)
tb = np.arange(int(2.5 * sr)) / sr
for k2, fr in enumerate([1318.5, 1760, 2637]):
    add(np.sin(2*np.pi*fr*tb) * np.exp(-tb/0.9) * 0.035, T0 + 0.6 + k2 * 0.12)

# ambient low air
amb = lowpass(rng.standard_normal(n), 0.99); amb /= np.abs(amb).max()
out += amb * 0.08 * np.clip(t / 1.5, 0, 1)

ir_len = int(1.5 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.45); ir[0] = 0; ir *= 0.025
mix = out + np.convolve(out, ir)[:n]
mix *= np.clip((D - t) / 0.6, 0, 1)
mix /= np.abs(mix).max() / 0.85
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
