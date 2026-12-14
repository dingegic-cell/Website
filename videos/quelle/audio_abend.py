import json, numpy as np, wave
info = json.load(open('timing.json')); D = info['D']; steps = info['hits']; OUTRO = info['forms'][0]
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(21); t = np.arange(n) / sr
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if i < n: out[i:j] += g * sig[:j - i]
def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = a * acc + (1 - a) * x[i]; y[i] = acc
    return y
# night wind
wind = lowpass(rng.standard_normal(n), 0.995); wind /= np.abs(wind).max()
wind *= 0.7 + 0.3 * np.sin(2 * np.pi * t / 9.0)
out += wind * 0.12 * np.clip(t / 2, 0, 1)
# crickets: short chirp trains (~4.6 kHz), two crickets panned by timing
for c, (f, rate, off) in enumerate([(4600, 1.7, 0.3), (4150, 1.3, 0.9)]):
    tt = off
    while tt < D - 1:
        for p in range(3):  # 3 pulses per chirp
            pl = int(0.018 * sr); tp = np.arange(pl) / sr
            pulse = np.sin(2 * np.pi * f * tp) * np.sin(np.pi * tp / 0.018) ** 2
            add(pulse, tt + p * 0.028, 0.035 if c == 0 else 0.025)
        tt += 1 / rate + rng.uniform(-0.08, 0.08)
# soft glass chime at each step and at the outro
tb = np.arange(int(3.5 * sr)) / sr
def chime(freqs, t0, g):
    for k, fr in enumerate(freqs):
        add((np.sin(2*np.pi*fr*tb) + .3*np.sin(2*np.pi*fr*2.01*tb)) * np.exp(-tb / 1.4) * (1 - np.exp(-tb / .01)), t0 + k * .09, g)
for i, s in enumerate(steps):
    chime([880 * 2 ** (i / 12 * 2), 1318.5], s + .1, .045)
chime([659.3, 880, 1318.5], OUTRO + .4, .04)
# whole mix fades to silence with the lights
night = np.clip((t - (OUTRO + 0.6)) / 3.0, 0, 1)
ir_len = int(2.0 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.6); ir[0] = 0; ir *= 0.02
mix = out + np.convolve(out, ir)[:n]
mix *= (1 - 0.6 * night) * np.clip((D - t) / 1.0, 0, 1)
mix /= np.abs(mix).max() / 0.7
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
