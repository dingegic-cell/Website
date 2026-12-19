"""Places Helmut (narrator), Mark (Dieter), Jonas (promo video) and Helmut Epic (stranger) on the scenes and derives the time warp
real->design. Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
V = {"H": load("v_helmut.mp3"), "M": load("v_mark.mp3"), "J": load("v_jonas.mp3"), "E": load("v_epic.mp3")}
# (voice, in, out, gap before, design time of its line, design time of the scene cut before it or None)
PH = [
 ("H", 0.05, 2.20, 0.10, 0.05, None),   # Die Führerscheinreform wurde angekündigt.
 ("H", 2.50, 4.92, 0.20, 0.8, None),    # Seitdem: null neue Fahrschüler.
 ("H", 5.25, 7.75, 3.10, 6.6, 3.0),     # Alle warten. Auf den billigen Führerschein.
 ("M", 0.05, 0.95, 0.60, 8.3, 8.0),     # Rechts vor links.
 ("M", 1.05, 2.30, 0.35, 9.2, None),    # Fragen?
 ("M", 3.00, 3.66, 1.00, 10.1, None),   # Keine Fragen.
 ("H", 8.10, 10.65, 0.70, 11.7, 11.5),  # Seine einzige Schülerin: ein Leitkegel.
 ("H", 11.15, 13.42, 0.40, 13.0, None), # Sie ist schon dreimal durch die Prüfung gefallen.
 ("H", 13.80, 16.75, 1.30, 15.2, 15.0), # Noch drei Monate, dann ist die Fahrschule pleite.
 ("J", 0.00, 1.24, 3.70, 22.2, 22.0),   # Alle warten auf die Reform.
 ("J", 1.55, 3.48, 0.35, 23.6, None),   # Weißt du, was passiert, wenn sie kommt?
 ("J", 3.74, 5.64, 0.30, 25.0, None),   # Alle melden sich am selben Tag an.
 ("J", 6.00, 8.38, 0.42, 26.6, None),   # Nächster freier Termin: in sieben Monaten.
 ("J", 8.64, 11.85, 0.31, 28.0, None),  # Wer jetzt anfängt, fährt schon, während die anderen noch warten.
 ("M", 3.66, 4.85, 2.10, 32.0, 30.0),   # Kegel, du bist raus.
 ("E", 0.05, 3.76, 2.50, 35.0, 33.0),   # Wir sind Fahrlehrer. Wer hat dieses Video gemacht?
]
starts, t = [], 0.0
for v, a, b, gap, *_ in PH: t += gap; starts.append(t); t += b - a
ends = [s + (b - a) for s, (v, a, b, *_) in zip(starts, PH)]
total = ends[-1] + .7 + 2.6
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (v, a, b, *_), st in zip(PH, starts):
    seg = V[v][int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
an = [(0.0, 0.0)]
for i, (v, a, b, gap, d, cut) in enumerate(PH):
    s = starts[i]; an.append((s, d))
    if cut is not None and cut < d: an.append((s - (d - cut), cut))
an += [(ends[8] + .3, 18.0)]                               # bills hold until the DM
an += [(ends[-1] + .3, 37.0), (ends[-1] + .7, 37.4)]
total = ends[-1] + .7 + 2.6; an += [(total, 40.0)]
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
