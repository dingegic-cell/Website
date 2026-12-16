"""Places Frank (Jonas) and the customer (Lina) on the takes and derives the time warp real->design
for video.html / sfx.py. Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
V = {"F": load("voice_frank.mp3"), "K": load("voice_kundin.mp3")}
# (voice, in, out, gap before, design time of its bubble, design start of its take or None)
PH = [
 ("F", 0.00, 1.80, 2.40, 2.4, 2.0),     # 1  Herzlich willkommen im Salon Fra…
 ("F", 2.00, 4.02, 0.25, 3.35, None),   # 2  Moment. Warum ist alles rosa?
 ("F", 4.47, 5.70, 0.75, 4.7, 4.3),     # 3  Hier sehen Sie unseren neuen…
 ("F", 6.14, 7.20, 0.45, 5.6, None),    # 4  Warum bin ich so klein?
 ("F", 7.75, 9.75, 0.75, 7.0, 6.6),     # 5  Unser Pflegespray macht jedes Haar weich…
 ("F", 10.22, 11.92, 0.45, 8.05, None), # 6  Ah! Meine Linse!!
 ("F", 12.50, 16.58, 0.75, 9.4, 9.0),   # 7  Herzlich willkommen bei, äh, äh, wie heiß ich nochmal?
 ("F", 17.00, 18.30, 0.75, 12.0, 11.6), # 8  Bei uns sitzt jeder Schnitt…
 ("K", 0.00, 2.28, 0.30, 12.85, None),  # 9  Hallo? Haben Sie heute noch was frei?
 ("F", 18.72, 21.28, 0.80, 14.3, 13.9), # 10 Okay, ganz ruhig. Diesmal klappt's.
 ("F", 21.55, 22.22, 1.55, 16.4, 16.0), # 11 Herzlich will…
 ("F", 22.58, 25.60, 1.73, 18.8, 18.4), # 12 Salon Frank! Ihr Friseur seit 1998!
 ("F", 26.08, 27.25, 0.30, 20.15, None),# 13 Perfekt! Endlich!
 ("F", 27.35, 28.40, 1.75, 22.45, None),# 14 Neeein!
]
TAIL, DESIGN_END = 3.2, 26.5
starts, t = [], 0.0
for v, a, b, gap, *_ in PH: t += gap; starts.append(t); t += b - a
ends = [s + (b - a) for s, (v, a, b, *_) in zip(starts, PH)]
total = t + TAIL
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (v, a, b, *_), st in zip(PH, starts):
    seg = V[v][int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
an = [(0.0, 0.0)]
for i, (v, a, b, gap, d, t0) in enumerate(PH):
    s = starts[i]
    if t0 is not None: an.append((s - (d - t0) - .2, t0 - .2))
    an.append((s, d)); an.append((s + .3, d + .3))
    if i == 4: an.append((s + (9.55 - a), 7.75))                     # spray at "weich"
    if i == 9: an += [(ends[i] + .15, 15.0), (ends[i] + .45, 15.3)]   # glitch, battery dead
    if i == 10: an += [(s + .35, 16.75), (s + 1.8, 18.2)]             # storage popup
    if i == 12: an += [(ends[i] + .3, 21.0), (ends[i] + 1.4, 22.1)]   # zoom on grey REC dot
an += [(ends[-1] + .3, 23.4), (total, DESIGN_END)]
an = sorted(set((round(r, 3), round(d, 3)) for r, d in an))
for (r0, d0), (r1, d1) in zip(an, an[1:]):
    assert r1 > r0 and d1 > d0, (r0, d0, r1, d1)
    sp = (d1 - d0) / (r1 - r0)
    if not .4 < sp < 2.6: print(f"note: design {d0}-{d1} at {sp:.2f}x over {r1 - r0:.2f}s")
tl = {"total": round(total, 3), "warp": an}
json.dump(tl, open("timeline.json", "w")); open("timeline.js", "w").write(f"window.TIMELINE = {json.dumps(tl)};\n")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "voice_aligned.wav"],
               input=np.repeat(out[:, None], 2, 1).tobytes(), check=True)
print(f"total {total:.2f}s")
