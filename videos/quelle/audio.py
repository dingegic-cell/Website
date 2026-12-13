import json, numpy as np, wave
info = json.load(open('timing.json')); D = info['D']; hits = info['hits']
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(1)

def add(sig, t0, gain=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if i < n: out[i:j] += gain * sig[:j - i]

# water drop "plink": upward pitch sweep (bubble resonance)
def plink(f0, f1, dur=0.11):
    t = np.arange(int(dur * sr)) / sr
    f = f0 + (f1 - f0) * (1 - np.exp(-t / 0.018))
    ph = 2 * np.pi * np.cumsum(f) / sr
    env = np.exp(-t / 0.035) * (1 - np.exp(-t / 0.001))
    return np.sin(ph) * env

def splash(dur=0.25):
    t = np.arange(int(dur * sr)) / sr
    x = rng.standard_normal(len(t))
    # band-ish filter via differencing + smoothing
    x = np.convolve(np.diff(x, prepend=0), np.ones(6) / 6, 'same')
    return x * np.exp(-t / 0.05) * 0.25

for k, h in enumerate(hits):
    f0 = 700 + rng.uniform(-60, 60); f1 = f0 * 2.1
    add(plink(f0, f1), h, 0.55)
    add(plink(f0 * 1.5, f1 * 1.4, 0.06), h + 0.045, 0.18)
    add(splash(), h, 0.6)
    add(plink(1500, 2300, 0.04), h - 0.34, 0.06)   # tiny release from tap

# soft water ambience: lowpassed noise, slowly swelling
noise = rng.standard_normal(n)
a = 0.985; amb = np.zeros(n); acc = 0.0
for i in range(n):
    acc = a * acc + (1 - a) * noise[i]; amb[i] = acc
amb /= np.abs(amb).max()
t = np.arange(n) / sr
env = np.clip(t / 1.5, 0, 1) * (0.10 + 0.08 * np.clip((t - hits[-1]) / 1.5, 0, 1))
out += amb * env

# gentle airy whoosh at the end (heart fully clean)
w0 = hits[-1] + 0.3; wl = int(2.5 * sr); tw = np.arange(wl) / sr
wn = np.convolve(rng.standard_normal(wl), np.ones(30) / 30, 'same')
add(wn * np.sin(np.pi * np.clip(tw / 2.5, 0, 1)) ** 2 * 0.9, w0)

# simple reverb: convolve with decaying noise
ir_len = int(1.2 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.35); ir[0] = 0; ir *= 0.03
wet = np.convolve(out, ir)[:n]
mix = out + wet
fade = np.clip((D - t) / 0.6, 0, 1); mix *= fade
mix /= np.abs(mix).max() / 0.85
pcm = (mix * 32767).astype(np.int16)
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print('ok', D)
