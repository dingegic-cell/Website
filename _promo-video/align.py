"""Cuts voice.mp3 into phrases, places them on the final timeline and derives the
time warp real->design that video.html and sfx.py use. Writes voice_aligned.wav,
timeline.json and timeline.js."""
import json, subprocess, numpy as np
SR = 48000
# (voice in, voice out, gap before this phrase in seconds)  – text for reference
SEGS = [
 (0.00, 0.50, 0.05),   # 1  Stopp!
 (0.70, 1.72, 0.64),   # 2  Nicht weiterscrollen!
 (1.90, 3.30, 0.60),   # 3  Du hast zwei Sekunden,
 (3.48, 4.70, 0.15),   # 4  dann ist dein Kunde weg.
 (4.95, 5.55, 1.00),   # 5  Außer,
 (5.75, 7.60, 0.15),   # 6  dein Video ist richtig gut!
 (7.85, 12.55, 0.35),  # 7  Ich mache Videos für ... und für dich.
 (12.75, 15.20, 0.20), # 8  Modern, cinematic, mit KI.
 (15.40, 17.00, 0.20), # 9  Ohne teures Filmteam.
 (17.35, 19.40, 0.45), # 10 Ab 4,99 Euro.
 (19.70, 22.25, 0.15), # 11 Für Instagram, TikTok und deine Website.
 (22.60, 23.82, 0.15), # 12 Null Aufwand für dich.
 (24.10, 25.30, 0.60), # 13 Und das Beste:
 (25.55, 28.90, 0.20), # 14 Fertig in 24 Stunden, sonst gibt's dein Geld zurück.
 (29.35, 30.05, 0.60), # 15 Übrigens:
 (30.25, 31.25, 0.15), # 16 Dieses Video hier?
 (31.70, 32.55, 0.25), # 17 Hab ich gemacht.
 (32.95, 35.28, 0.50), # 18 Und es kostet nur 4,99 Euro.
 (35.45, 36.36, 0.35), # 19 Dein Unternehmen,
 (36.55, 37.30, 0.10), # 20 dein Verein,
 (37.50, 38.30, 0.10), # 21 dein Video.
 (38.68, 40.65, 0.30), # 22 Schreib mir jetzt, Link in der Bio.
]
TAIL = 1.0
# (design time in the animation, phrase number, time of the word in voice.mp3[, seconds that play at normal speed])
ANCHORS = [
 (0.25, 1, 0.20), (1.25, 2, 0.76), (3.08, 3, 2.02), (4.9, 4, 3.54), (5.35, 4, 4.24),
 (7.1, 5, 5.04), (7.85, 6, 5.84), (8.35, 6, 6.52), (9.65, 7, 8.02), (13.45, 7, 12.0),
 (14.2, 8, 12.98), (15.0, 8, 13.36), (15.8, 8, 14.58), (16.8, 9, 15.58), (18.0, 9, 17.0),
 (18.7, 10, 17.38, .45), (19.5, 11, 19.74, .45), (20.3, 12, 22.70, .45), (21.1, 12, 23.76, .4),
 (22.6, 13, 24.28, .35), (23.0, 14, 26.04, .3), (24.6, 14, 27.54), (26.6, 15, 29.40),
 (27.3, 16, 30.28), (28.2, 17, 31.78), (29.5, 18, 33.08), (29.9, 18, 33.76),
 (31.8, 19, 35.52), (32.3, 20, 36.62), (32.8, 21, 37.60), (33.5, 22, 38.66), (34.3, 22, 39.80),
]
DESIGN_END = 35.5

voice = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "voice.mp3", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, dtype=np.float32)
starts, t = [], 0.0
for vin, vout, gap in SEGS:
    t += gap; starts.append(t); t += vout - vin
total = t + TAIL
out = np.zeros(int(total * SR) + 1, np.float32)
fade = int(0.015 * SR)
for (vin, vout, _), st in zip(SEGS, starts):
    seg = voice[int(vin * SR): int(vout * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
warp = [(0.0, 0.0)]
for a in ANCHORS:
    d, s, w = a[:3]; r = round(starts[s - 1] + (w - SEGS[s - 1][0]), 3)
    warp.append((r, d))
    if len(a) > 3: warp.append((round(r + a[3], 3), round(d + a[3], 3)))
warp.append((round(total, 3), DESIGN_END))
for (r0, d0), (r1, d1) in zip(warp, warp[1:]):
    assert r1 > r0 and d1 > d0, (r0, d0, r1, d1)
    sp = (d1 - d0) / (r1 - r0)
    if not 0.4 < sp < 2.6: print(f"note: design {d0}-{d1} plays at {sp:.2f}x")
json.dump({"total": round(total, 3), "warp": warp}, open("timeline.json", "w"))
open("timeline.js", "w").write(f"window.TIMELINE = {json.dumps({'total': round(total, 3), 'warp': warp})};\n")
st = np.repeat(out[:, None], 2, 1)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "voice_aligned.wav"], input=st.tobytes(), check=True)
print(f"total {total:.2f}s")
