# Soul meets Heide – Website

Statische Website für „Soul meets Heide – Lüneburgs Soul Night“. Kein Framework, kein Build-Server nötig:
reines HTML, CSS und JavaScript, Schriften, Fotos und Film liegen im Projekt.

**Vorschau:** https://ddaehling.github.io/soul-meets-heide/

## Aufbau

| Ordner / Datei | Inhalt |
|---|---|
| `site/` | die fertige Seite (wird veröffentlicht) |
| `site/assets/css/main.css` | Gestaltung |
| `site/assets/js/main.js` | Interaktion (Hero, Uhr im Zeitstrahl, Film, Galerie, Sprache, Ticketshop) |
| `src/event.json` | **Stand der nächsten Ausgabe** – Termin, Ort, Line-up, Vorverkauf an/aus |
| `src/news.json` | **Beiträge aus der Facebook-Gruppe** für den News-Bereich |
| `src/images.json`, `src/logo_data.json` | werden von den Werkzeugen erzeugt |
| `tools/build.py` | baut `site/index.html` (alle Texte Deutsch/Englisch stehen dort) |
| `tools/images.py` | erzeugt die Web-Bildgrößen aus den Originalfotos |
| `tools/build_logo.py` | baut die Logo-Dateien aus dem nachgezeichneten Entwurf |

## Häufige Änderungen

**Vorverkauf starten:** in `src/event.json` unter `event` das Feld `state` auf `"onsale"` setzen und
`date` (z. B. `"2027-10-16"`), `venue`, `city`, `doors`, `priceFrom`, `motto` und `lineup` füllen.
Wie das aussieht, zeigt die Vorschau mit Beispieldaten: `…/?preview=onsale`.

**Neuer Beitrag im News-Bereich:** in `src/news.json` oben in `posts` einen Eintrag ergänzen
(Datum, deutscher und englischer Text, Link zum Facebook-Beitrag).

**Danach:** `python3 tools/build.py` ausführen und die Änderung zu GitHub pushen –
oder die JSON-Datei direkt auf github.com bearbeiten: die Seite wird dann automatisch neu gebaut und veröffentlicht.

## Lokal ansehen

```bash
python3 tools/build.py
python3 -m http.server 8765 --directory site
```

## Hinweise

- **Datenschutz:** Die Seite lädt nichts von Dritten, bevor Besucher es wollen. Der Eventim-Light-Shop
  wird erst nach Klick geladen; Facebook-Beiträge sind als Text gespiegelt (Facebook bietet für Gruppen keine Einbettung an).
- **Sprache:** Deutsch und Englisch; die Seite wählt nach Browsersprache, umschaltbar oben rechts (`?lang=en` erzwingt Englisch).
- **Suchmaschinen:** Solange die Seite als Vorschau läuft, ist sie auf „noindex“ gestellt (`src/event.json` → `site.noindex`).
- **Fotos:** Thomas Laukat (lauk.at). Die Ausschnitte lassen das alte Logo-Wasserzeichen der Originale bewusst weg.
- **Schriften:** Fraunces und Archivo, beide unter der SIL Open Font License (Lizenztexte in `site/assets/fonts/`).
