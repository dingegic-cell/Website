"""Places the narrator (Helmut) on the scenes and derives the time warp real->design.
Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
V = {"H": load("v_helmut.wav")}   # ElevenLabs take slowed to 88 % (atempo, pitch kept)
# (voice, in, out, gap before, design time of its line, design time of the scene cut before it or None)
PH = [
 ("H", 0.05, 0.95, 0.10, 0.1, None),    # Gleiche Pizza.
 ("H", 1.48, 2.55, 0.45, 0.75, None),   # Gleicher Preis.
 ("H", 2.94, 4.50, 0.40, 1.4, None),    # Einer ist pleite.
 ("H", 5.00, 7.32, 0.70, 3.25, 3.0),    # Laden A postet ein Foto.
 ("H", 7.52, 10.55, 0.30, 5.0, None),   # Laden B postet zehn Sekunden.
 ("H", 11.01, 12.33, 0.50, 8.15, 8.0),  # Eine Woche später.
 ("H", 12.88, 15.13, 2.20, 12.4, 12.0), # Der Unterschied war kein besseres Essen.
 ("H", 15.49, 17.18, 1.70, 15.95, 14.4),# Es waren zehn Sekunden.
 ("H", 17.66, 19.14, 0.60, 17.3, 17.2), # Deine zehn Sekunden?
 ("H", 19.83, 20.64, 0.40, 17.9, None), # Machen wir.
 ("H", 21.16, 23.09, 0.35, 18.5, None), # In 24 Stunden.
]
starts, t = [], 0.0
for v, a, b, gap, *_ in PH: t += gap; starts.append(t); t += b - a
ends = [s + (b - a) for s, (v, a, b, *_) in zip(starts, PH)]
total = ends[-1] + 1.9
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (v, a, b, *_), st in zip(PH, starts):
    seg = V[v][int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
an = [(0.0, 0.0)]
for i, (v, a, b, gap, d, cut) in enumerate(PH):
    s = starts[i]; an.append((s, d))
    if cut is not None and cut < d: an.append((s - (d - cut), cut))
an += [(ends[-1] + .6, 19.7)]
total = ends[-1] + 1.9; an += [(total, 21.0)]
an = sorted(set((round(r, 3), round(d, 3)) for r, d in an))
for (r0, d0), (r1, d1) in zip(an, an[1:]):
    assert r1 > r0 and d1 > d0, (r0, d0, r1, d1)
    sp = (d1 - d0) / (r1 - r0)
    if not .3 < sp < 2.6: print(f"note: design {d0}-{d1} at {sp:.2f}x over {r1 - r0:.2f}s")
tl = {"total": round(total, 3), "warp": an}
json.dump(tl, open("timeline.json", "w")); open("timeline.js", "w").write(f"window.TIMELINE = {json.dumps(tl)};\n")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "voice_aligned.wav"],
               input=np.repeat(out[:, None], 2, 1).tobytes(), check=True)
print(f"total {total:.2f}s")
