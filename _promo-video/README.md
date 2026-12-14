# KI-Video-Werbung (ca. 43 s, 9:16, mit Sprecher und Soundeffekten, ohne Musik)

Fertiges Video: `KI-Video-Werbung.mp4` (1080×1920, 30 fps, für Reels / TikTok / Shorts / WhatsApp-Status)

Sprecher: ElevenLabs-Aufnahme `voice.mp3`. Sie wird in Satzteile geschnitten und jeder Satz auf seine Szene gelegt (`align.py`). Die Animationen werden per Zeitverzerrung an die Sprache angepasst. Die Zeiten in der Tabelle sind die Animationszeiten vor dieser Anpassung.

## Skript

| Zeit | Bild / Text | Sound |
| --- | --- | --- |
| 0–3 s | **STOPP.** – „Nicht weiterscrollen.“ | Aufprall, Kamera wackelt |
| 3–7 s | „Du hast **2 Sekunden**.“ Countdown-Balken läuft ab – „Dann ist dein Kunde **weg**.“ | Uhr tickt, Glitch, Wisch |
| 7–9,6 s | „Außer … dein Video **ist richtig gut**.“ | Whoosh, Aufprall, Anstieg |
| 9,6–14 s | „Videos für“ – Bäckerei, Sportverein, Handwerksbetrieb, Café, Fitnessstudio, Friseursalon, Event – „… und für DICH.“ | Kamera-Auslöser bei jedem Schnitt |
| 14–18 s | **Modern. Cinematic. Mit KI.** – „Ohne teures Filmteam.“ | 3 Schläge |
| 18–22,5 s | Was du bekommst: **ab 4,99 €** – auch für Vereine · für Instagram, TikTok & Website · null Aufwand · **fertig in max. 24 Stunden** (gold, Überleitung zur Garantie) | Pop bei jedem Haken |
| 22,5–26,5 s | **24-h-Garantie** in Gold: „Und das Beste:“ – Stempel „MAX. 24h FERTIG“ mit ablaufendem Uhr-Ring – „Am selben Tag fertig. **Sonst Geld zurück.**“ – „100 % Geld-zurück-Garantie“ | Stempel-Aufprall, Uhr tickt, Glocke |
| 26,5–31,7 s | „Übrigens … Dieses Video hier? **Hab ich gemacht.**“ + „Export fertig ✓“-Benachrichtigung – „Und es kostet nur:“ Preisschild **4,99 €** – „Preise ab 4,99 €“ | Aufprall, Benachrichtigungston, Kassen-„Ka-ching“ |
| 31,7–35,5 s | „Dein Unternehmen. Dein Verein. **Dein Video.**“ – Button „Jetzt Nachricht schreiben“ – goldenes Abzeichen „24 h fertig – oder Geld zurück“ – „Ab 4,99 € · Link in Bio“ | Aufprall, Tipp-Klick |

## Ändern & neu erzeugen

- Texte und Animation: `video.html` (im Browser öffnen = Vorschau in Endlosschleife)
- Soundeffekte und Timing: `sfx.py`

```bash
python3 align.py                    # schneidet voice.mp3, erzeugt voice_aligned.wav + timeline.js/json
python3 sfx.py                      # erzeugt sfx.wav
node render.js frames.mp4           # rendert die Bilder (Playwright + ffmpeg)
ffmpeg -i frames.mp4 -i sfx.wav -i voice_aligned.wav -filter_complex "[2:a]asplit=2[v][vsc];[1:a][vsc]sidechaincompress=threshold=0.02:ratio=6:attack=5:release=350[sd];[sd]volume=0.7[sd2];[v][sd2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" -map 0:v -map "[a]" -c:v libx264 -b:v 9M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart KI-Video-Werbung.mp4
```
