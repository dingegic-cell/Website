# KI-Video-Werbung (35,5 s, 9:16, mit Soundeffekten, ohne Musik)

Fertiges Video: `KI-Video-Werbung.mp4` (1080×1920, 30 fps, für Reels / TikTok / Shorts / WhatsApp-Status)

## Skript

| Zeit | Bild / Text | Sound |
| --- | --- | --- |
| 0–3 s | **STOPP.** – „Nicht weiterscrollen.“ | Aufprall, Kamera wackelt |
| 3–7 s | „Du hast **2 Sekunden**.“ Countdown-Balken läuft ab – „Dann ist dein Kunde **weg**.“ | Uhr tickt, Glitch, Wisch |
| 7–9,6 s | „Außer … dein Video **ist richtig gut**.“ | Whoosh, Aufprall, Anstieg |
| 9,6–14 s | „Videos für“ – Bäckerei, Sportverein, Handwerksbetrieb, Café, Fitnessstudio, Friseursalon, Event – „… und für DICH.“ | Kamera-Auslöser bei jedem Schnitt |
| 14–18 s | **Modern. Cinematic. Mit KI.** – „Ohne teures Filmteam.“ | 3 Schläge |
| 18–22,5 s | Was du bekommst: **fertig in max. 24 Stunden** (gold hervorgehoben) · **ab 4,99 €** – auch für Vereine · für Instagram, TikTok & Website · null Aufwand | Pop bei jedem Haken |
| 22,5–26,5 s | **24-h-Garantie** in Gold: „Und das Beste:“ – Stempel „MAX. 24h FERTIG“ mit ablaufendem Uhr-Ring – „Am selben Tag fertig. **Sonst Geld zurück.**“ – „100 % Geld-zurück-Garantie“ | Stempel-Aufprall, Uhr tickt, Glocke |
| 26,5–31,7 s | „Übrigens … Dieses Video hier? **Hab ich gemacht.**“ + „Export fertig ✓“-Benachrichtigung – „Und es kostet nur:“ Preisschild **4,99 €** – „Preise ab 4,99 €“ | Aufprall, Benachrichtigungston, Kassen-„Ka-ching“ |
| 31,7–35,5 s | „Dein Unternehmen. Dein Verein. **Dein Video.**“ – Button „Jetzt Nachricht schreiben“ – goldenes Abzeichen „24 h fertig – oder Geld zurück“ – „Ab 4,99 € · Link in Bio“ | Aufprall, Tipp-Klick |

## Ändern & neu erzeugen

- Texte und Animation: `video.html` (im Browser öffnen = Vorschau in Endlosschleife)
- Soundeffekte und Timing: `sfx.py`

```bash
python3 sfx.py                      # erzeugt sfx.wav
node render.js frames.mp4           # rendert die Bilder (Playwright + ffmpeg)
ffmpeg -i frames.mp4 -i sfx.wav -c:v libx264 -b:v 9M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart KI-Video-Werbung.mp4
```
