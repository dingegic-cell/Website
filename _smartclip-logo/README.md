# Smartclip – Logo

| Datei | Wofür |
| --- | --- |
| `smartclip-profilbild.png` | Profilbild für TikTok / Instagram (1080×1080, wird rund zugeschnitten) |
| `smartclip-icon.png` / `.svg` | Symbol mit abgerundeten Ecken (App-Icon, WhatsApp, Visitenkarte) |
| `smartclip-icon-weiss.png` / `.svg` | Weißes Symbol ohne Hintergrund, als Wasserzeichen in Videos |
| `smartclip-logo-hell.png` / `.svg` | Logo mit Schriftzug für **dunkle** Hintergründe |
| `smartclip-logo-dunkel.png` / `.svg` | Logo mit Schriftzug für **helle** Hintergründe |
| `smartclip-vorschau.png` | Übersicht aller Varianten |

Idee: Ein Play-Button, der in zwei Teile geschnitten ist (= Clip/Schnitt), dazu KI-Funken (= smart). Farben und Schrift (Outfit, SIL OFL) wie im Werbevideo.
Farben: `#7c5cff` (Lila) → `#22d3ee` (Türkis) → `#ff4fa3` (Pink), Hintergrund `#06060b`.

Die SVG-Dateien enthalten den Schriftzug als Pfade, brauchen also keine installierte Schrift. Neu erzeugen: `python3 build_logo.py && node render_png.js`.
