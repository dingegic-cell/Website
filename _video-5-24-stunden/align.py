"""Places the narrator (Helmut) on the scenes and derives the time warp real->design.
Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
V = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "voice.mp3", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
# (in, out, gap before, design time of its caption, design time of the scene cut before it or None)
PH = [
 (0.02, 1.60, 0.15, 0.05, None),   # Noch 24 Stunden.
 (2.02, 4.88, 0.45, 1.65, None),   # Dann muss Luca seine Pizzeria für immer schließen.
 (5.34, 6.56, 0.60, 3.25, 3.0),    # Kein einziger Gast.
 (7.00, 8.00, 0.40, 4.6, None),    # Den ganzen Tag.
 (8.43, 11.84, 0.55, 6.05, 5.8),   # Die Bank gibt ihm Zeit bis morgen, sechs Uhr.
 (12.31, 14.40, 0.60, 8.65, 8.4),  # Dann gibt auch noch der Ofen auf.
 (14.77, 17.45, 0.90, 11.25, 11.0),# Seine letzte Idee. Ein Video.
 (17.94, 19.42, 0.50, 12.95, None),# Einundvierzig Aufrufe.
 (19.91, 20.96, 0.45, 14.0, None), # Nichts passiert.
 (21.41, 22.34, 0.80, 14.95, 14.6),# Er gibt auf.
 (22.78, 24.08, 2.73, 18.5, None), # Sechs Uhr morgens.
 (24.41, 26.24, 0.45, 19.65, None),# Die Schlange geht bis um die Ecke.
 (26.79, 28.10, 0.60, 21.85, 21.6),# Was war in dem Video?
]
DESIGN_END = 26.5
starts, t = [], 0.0
for a, b, gap, *_ in PH: t += gap; starts.append(t); t += b - a
ends = [s + (b - a) for s, (a, b, *_) in zip(starts, PH)]
end_card = ends[-1] + 1.0
total = end_card + (DESIGN_END - 24.0)
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (a, b, *_), st in zip(PH, starts):
    seg = V[int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
an = [(0.0, 0.0)]
for i, (a, b, gap, d, cut) in enumerate(PH):
    s = starts[i]
    if cut is not None: an.append((s - (d - cut), cut))
    an.append((s, d))
    if i == 9: an.append((s + (18.5 - d) - .01, 18.49))   # after "Er gibt auf": countdown + black at normal speed
an += [(end_card, 24.0), (total, DESIGN_END)]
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
