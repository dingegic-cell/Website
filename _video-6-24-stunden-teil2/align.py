"""Places Helmut (narrator), Noergel (Nonna), Leon (Luca) and Jonas (man in the suit) on the scenes and derives
the time warp real->design. Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
V = {"H": load("v_helmut.mp3"), "N": load("v_noergel.mp3"), "L": load("v_leon.mp3"), "J": load("v_jonas.mp3")}
# (voice, in, out, gap before, design anchor of its start or None)
PH = [
 ("H", 0.02, 2.15, 0.10, 0.05),   # 0  Vierhundertzwölftausend Aufrufe.
 ("H", 2.58, 3.56, 0.20, None),   # 1  In einer Nacht.
 ("H", 3.98, 6.68, 0.25, 1.55),   # 2  Und Luca hat das Video nicht mal selbst gemacht.
 ("L", 0.00, 2.05, 1.05, 4.15),   # 3  Pizza. Ist gut. Bitte kommen.
 ("H", 6.93, 8.86, 0.25, 6.0),    # 4  Das war Lucas Video.
 ("H", 9.32, 10.97, 0.45, 6.5),   # 5  Einundvierzig Aufrufe.
 ("H", 11.38, 13.80, 0.35, 7.4),  # 6  Achtunddreißig davon: seine Mutter.
 ("H", 14.08, 17.02, 0.60, 8.6),  # 7  Um drei Uhr zwölf kommentiert jemand.
 ("H", 17.55, 18.45, 0.40, None), # 8  Seine Oma.
 ("H", 18.92, 20.00, 0.25, None), # 8b Dreiundachtzig.
 ("N", 0.02, 3.08, 0.85, 11.35),  # 9  Mein Enkel macht seit elf Jahren …
 ("N", 3.40, 5.74, 0.35, 13.2),   # 10 Um sechs Uhr nimmt ihm die Bank alles weg.
 ("N", 6.14, 7.68, 0.40, 14.8),   # 11 Also kommt ihr morgen essen.
 ("N", 8.08, 10.14, 0.50, 16.2),  # 12 Wer nicht kommt, kriegt Ärger mit mir.
 ("H", 20.55, 24.63, 1.40, 18.2), # 13 Halb Deutschland hatte plötzlich Angst …
 ("H", 25.23, 26.67, 1.20, 22.3), # 14 Es gab nur ein Problem.
 ("J", 0.03, 1.80, 3.30, 28.3),   # 15 Herr Luca? Wir müssen reden.
]
CUT = {3: 3.8, 5: 6.4, 7: 8.4, 10: 11.0, 14: 18.0, 15: 22.0}   # scene cut shortly before the phrase
starts, t = [], 0.0
for v, a, b, gap, _ in PH: t += gap; starts.append(t); t += b - a
ends = [s + (b - a) for s, (v, a, b, *_) in zip(starts, PH)]
total = ends[-1] + .25 + .5 + 2.5
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (v, a, b, *_), st in zip(PH, starts):
    seg = V[v][int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
an = [(0.0, 0.0)]
for i, (v, a, b, gap, d) in enumerate(PH):
    s = starts[i]
    if d is not None: an.append((s, d))
    if CUT.get(i) is not None: an.append((s - (d - CUT[i]) , CUT[i]))
an.append((ends[2] + .25, 3.0))                       # rewind right after the hook
an.append((ends[13] - .05, 16.45))                    # rolling pin hits the table on "mir"
an.append((ends[13] + .25, 16.75))
an += [(ends[-1] + .25, 29.0), (ends[-1] + .75, 29.5), (total, 32.0)]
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
