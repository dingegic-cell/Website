"""Places Helmut (narrator), Jonas (banker), Noergel (Nonna) and Leon (Luca) on the scenes and derives the time warp
real->design. Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
V = {"H": load("v_helmut.mp3"), "J": load("v_jonas.mp3"), "N": load("v_noergel.mp3"), "L": load("v_leon.mp3")}
# (voice, in, out, gap before, design time of its line, design time of the scene cut before it or None)
PH = [
 ("H", 0.05, 2.40, 0.10, 0.05, None),   # Der Mann im Anzug war von der Bank.
 ("H", 2.82, 4.82, 0.25, 1.6, None),    # Und er hatte einen Umschlag dabei.
 ("H", 5.50, 7.55, 0.50, 3.1, 3.0),     # 312 Menschen wurden still.
 ("J", 0.03, 2.90, 0.35, 4.4, None),    # Herr Luca, das muss ich Ihnen persönlich geben.
 ("L", 0.03, 1.33, 0.40, 6.4, None),    # Ich weiß. Ich schließ ab.
 ("H", 8.15, 9.62, 0.60, 8.1, 8.0),     # Dann teilte sich die Menge.
 ("N", 0.05, 2.03, 2.20, 12.2, 12.0),   # Junger Mann. Was steht in dem Brief?
 ("J", 3.12, 4.72, 0.45, 14.0, None),   # Ich… äh…
 ("J", 5.04, 8.90, 0.50, 15.6, None),   # Kreditverlängerung. Zwölf Monate. War von Anfang an so geplant.
 ("H", 10.22, 12.56, 0.35, 17.8, None), # Es war nicht von Anfang an so geplant.
 ("J", 9.34, 15.20, 0.40, 19.2, None),  # Und… vier Pizzen zum Mitnehmen…
 ("N", 2.40, 4.26, 0.60, 22.05, 22.0),  # Gut. Dann hilfst du kneten.
 ("H", 13.03, 15.60, 0.60, 24.0, None), # Um halb sieben knetete die Bank Teig.
 ("L", 1.75, 3.65, 1.80, 28.3, 28.0),   # Nonna… wir haben's geschafft.
 ("N", 4.46, 6.30, 0.45, 30.0, None),   # Natürlich. Ich hab's ja gesagt.
 ("H", 16.10, 19.75, 0.70, 32.4, 32.0), # Doch auf der anderen Straßenseite ging gerade ein Licht an.
]
starts, t = [], 0.0
for v, a, b, gap, *_ in PH: t += gap; starts.append(t); t += b - a
ends = [s + (b - a) for s, (v, a, b, *_) in zip(starts, PH)]
total = ends[-1] + .3 + .5 + 2.5
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (v, a, b, *_), st in zip(PH, starts):
    seg = V[v][int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
an = [(0.0, 0.0)]
for i, (v, a, b, gap, d, cut) in enumerate(PH):
    s = starts[i]; an.append((s, d))
    if cut is not None and cut < d: an.append((s - (d - cut), cut))
an += [(ends[5] + .3, 9.3)]                                # Nonna starts walking right after "die Menge"
an += [(ends[-1] + .3, 35.5), (ends[-1] + .8, 36.0), (total, 38.5)]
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
