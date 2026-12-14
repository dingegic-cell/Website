import json, numpy as np, wave
info = json.load(open('timing.json')); D = info['D']; hits = info['hits']
DOME = hits[-1] + 0.4; TRANS = hits[-1] + 3.6; VOX = info['forms'][2]
sr = 44100; n = int(D * sr); out = np.zeros(n); rng = np.random.default_rng(8); t = np.arange(n) / sr
def add(sig, t0, g=1.0):
    i = int(t0 * sr); j = min(n, i + len(sig))
    if i < n: out[i:j] += g * sig[:j - i]
def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = a * acc + (1 - a) * x[i]; y[i] = acc
    return y
# soft swish while each brick flies in
for h in hits:
    m = int(0.9 * sr); tt = np.arange(m) / sr
    x = rng.standard_normal(m); hp = x - lowpass(x, 0.9)
    add(hp * np.sin(np.pi * tt / 0.9) ** 2 * 0.05, h - 0.9)
# stone "thock" on landing: short wooden/stone knock
for k, h in enumerate(hits):
    td = np.arange(int(0.5 * sr)) / sr
    f0 = 150 + (k % 4) * 6
    body = (np.sin(2*np.pi*f0*td) + .5*np.sin(2*np.pi*f0*2.7*td)) * np.exp(-td / 0.07)
    click = lowpass(rng.standard_normal(len(td)), 0.4) * np.exp(-td / 0.008)
    add(body * 0.7 + click * 0.5, h)
    tg = np.arange(int(0.8 * sr)) / sr   # tiny golden sparkle
    add(np.sin(2*np.pi*(2093 + 60*(k%4))*tg) * np.exp(-tg/0.25) * 0.03, h + 0.02)
# dome rising: airy swell + bright shimmer
m = int(1.6 * sr); tt = np.arange(m) / sr
x = rng.standard_normal(m); hp = x - lowpass(x, 0.8)
add(hp * np.sin(np.pi * np.clip(tt / 1.6, 0, 1)) ** 2 * 0.18, DOME - 0.2)
tb = np.arange(int(3 * sr)) / sr
for k2, fr in enumerate([1046.5, 1318.5, 1568, 2093]):
    add(np.sin(2*np.pi*fr*tb) * np.exp(-tb/1.1) * 0.03, DOME + 0.5 + k2 * 0.1)
# transition
m = int(2.2 * sr); tt = np.arange(m) / sr
x = rng.standard_normal(m); hp = x - lowpass(x, 0.85)
add(hp * np.sin(np.pi * np.clip(tt / 2.2, 0, 1)) ** 2 * 0.22, TRANS)
for k2, fr in enumerate([1318.5, 1760, 2637]):
    add(np.sin(2*np.pi*fr*tb) * np.exp(-tb/0.9) * 0.035, TRANS + 0.6 + k2 * 0.12)
# Arabic voice-over (dry + light room)
import subprocess
raw = subprocess.run(['ffmpeg','-v','error','-i','voice/ar_trim.wav','-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout
vox = np.frombuffer(raw, np.int16).astype(float) / 32768.0
vox = vox / np.abs(vox).max()
voice = np.zeros(n); i0 = int(VOX * sr); voice[i0:i0+len(vox)] = vox[:max(0, n-i0)]
# ambience: gentle breeze
amb = lowpass(rng.standard_normal(n), 0.99); amb /= np.abs(amb).max()
out += amb * 0.08 * np.clip(t / 1.5, 0, 1)
ir_len = int(1.5 * sr); ti = np.arange(ir_len) / sr
ir = rng.standard_normal(ir_len) * np.exp(-ti / 0.45); ir[0] = 0; ir *= 0.025
mix = out + np.convolve(out, ir)[:n]
mix /= np.abs(mix).max() / 0.55          # music-free bed a bit lower
vir = ir * 0.6
mix = mix + 0.95 * (voice + np.convolve(voice, vir)[:n])
mix *= np.clip((D - t) / 0.8, 0, 1); mix /= np.abs(mix).max() / 0.85
with wave.open('audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('ok')
