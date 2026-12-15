"""Places the three ElevenLabs voices (Jonas, Bernd, Agentur) on the chat story and derives the
time warp real->design for video.html / sfx.py. Writes voice_aligned.wav, timeline.json, timeline.js."""
import json, subprocess, numpy as np
SR = 48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32)
V = {"J": load("voice_jonas.mp3"), "B": load("voice_bernd.mp3"), "A": load("voice_agentur.mp3")}
# (voice, in, out, gap before) – in the order they are heard
PH = [
 ("J", 0.00, 1.85, 0.15),   # 1  Bäcker Bernd braucht ein Werbevideo.
 ("B", 0.00, 3.38, 0.25),   # 2  Hi! Ich brauche ein Werbevideo für meine Bäckerei.
 ("A", 0.00, 2.45, 0.55),   # 3  Sehr gerne, wir starten mit einem Kick-off-Meeting,
 ("A", 2.60, 7.60, 0.15),   # 4  danach Moodboard, Storyboard, Casting, Drehtag und drei Feedbackschleifen,
 ("A", 7.62, 12.10, 0.35),  # 5  fertig in acht Wochen, 4.800 Euro, zuzüglich Mehrwertsteuer.
 ("B", 3.55, 5.25, 0.30),   # 6  Für 30 Sekunden Croissant?
 ("B", 5.50, 7.50, 0.15),   # 7  Ich verkaufe Brötchen, keine Aktien.
 ("B", 7.70, 9.95, 1.00),   # 8  Hi! Ich brauche ein Werbevideo.
 ("J", 2.00, 4.10, 0.50),   # 9  Klar, schick mir drei Fotos.
 ("J", 4.28, 5.12, 1.30),   # 10 Am nächsten Morgen,
 ("J", 5.36, 5.80, 1.30),   # 11 fertig.
 ("B", 10.10, 11.95, 0.35), # 12 Was? Was kostet das?
 ("J", 6.16, 7.55, 0.50),   # 13 4,99 Euro.
 ("B", 12.38, 14.50, 0.35), # 14 Mir ist grad mein Croissant runtergefallen.
 ("J", 7.76, 10.45, 1.20),  # 15 Videos für deine Firma in 24 Stunden.
]
TAIL = 1.8
# (design time, phrase, word time in that voice file[, seconds at normal speed])
AN = [
 (0.1, 1, 0.0), (2.2, 2, 0.0, .3), (4.4, 3, 0.0, .3), (6.3, 4, 2.68, .3), (8.5, 5, 7.68, .4),
 (10.2, 6, 3.62, .3), (11.6, 7, 5.56, .4), (13.6, 8, 7.74, .3), (15.0, 9, 2.02, .3),
 (16.3, 10, 4.32 - 0.9, .3), (17.5, 10, 4.32, .3), (18.3, 11, 5.42 - 0.9, .3), (19.6, 11, 5.42, .3),
 (20.9, 12, 10.16, .3), (22.5, 13, 6.22, .4), (23.9, 14, 12.44, .35), (24.3, 14, 14.36 - 0.65), (25.05, 14, 14.46),
 (25.6, 15, 7.82 - 0.7), (26.1, 15, 7.82), (26.4, 15, 9.04),
]
DESIGN_END = 29.5
starts, t = [], 0.0
for v, a, b, gap in PH: t += gap; starts.append(t); t += b - a
total = t + TAIL
out = np.zeros(int(total * SR) + 1, np.float32); fade = int(.012 * SR)
for (v, a, b, _), st in zip(PH, starts):
    seg = V[v][int(a * SR): int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(st * SR); out[i:i + len(seg)] += seg
warp = [(0.0, 0.0)]
for x in AN:
    d, ph, w = x[:3]; r = round(starts[ph - 1] + (w - PH[ph - 1][1]), 3); warp.append((r, d))
    if len(x) > 3: warp.append((round(r + x[3], 3), round(d + x[3], 3)))
warp.append((round(total, 3), DESIGN_END))
for (r0, d0), (r1, d1) in zip(warp, warp[1:]):
    assert r1 > r0 and d1 > d0, (r0, d0, r1, d1)
    sp = (d1 - d0) / (r1 - r0)
    if not .4 < sp < 2.6: print(f"note: design {d0}-{d1} at {sp:.2f}x over {r1 - r0:.2f}s")
json.dump({"total": round(total, 3), "warp": warp}, open("timeline.json", "w"))
open("timeline.js", "w").write(f"window.TIMELINE = {json.dumps({'total': round(total, 3), 'warp': warp})};\n")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "voice_aligned.wav"],
               input=np.repeat(out[:, None], 2, 1).tobytes(), check=True)
print(f"total {total:.2f}s")
