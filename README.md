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
| `tools/build.py` | baut `site/index.html`, `impressum.html`, `datenschutz.html`, `404.html`, den News-Feed `feed.xml` und das Kalender-Abo `soul-meets-heide.ics` (alle Texte Deutsch/Englisch stehen dort) |
| `tools/images.py` | erzeugt die Web-Bildgrößen aus den Originalfotos |
| `tools/build_logo.py` | baut die Logo-Dateien aus dem nachgezeichneten Entwurf |
| `tools/story.mjs` | erzeugt die drei Hochkant-Bilder „Für deine Story“ (braucht Node, `playwright-core` und Chrome; nur nötig, wenn sich die Motive ändern) |

## Häufige Änderungen

**Vorverkauf starten:** in `src/event.json` unter `event` das Feld `state` auf `"onsale"` setzen und
`date` (z. B. `"2027-10-16"`), `venue`, `city`, `doors`, `priceFrom`, `motto` und `lineup` füllen.
Zum Line-up gehören `live` (Act), `feat` (Namen hinter „feat.“), `djs` (Liste), `about_de` / `about_en` (ein, zwei Sätze zum Act),
`cover` (Bild für die Plattenhülle), `coverPos` (Bildausschnitt, z. B. `"69% 50%"`) und `listen` (Songtitel zum Reinhören, je `{"t": Titel, "q": Suchbegriff}`).
`priceNote_de` / `priceNote_en` setzen einen kurzen Zusatz hinter den Preis (z. B. „Early Bird bis 31. Mai“). Was fehlt, wird einfach weggelassen.
Wie das aussieht, zeigt die Vorschau mit Beispieldaten: `…/?preview=onsale`.

**Vorverkaufsstart ankündigen:** `event.presaleStart` (z. B. `"2027-05-01"`) trägt den Tag in das Kalender-Abo und den RSS-Feed ein.

**Telefonnummer:** `event.phone` steht im Impressum. Mit `event.showPhone: true` erscheint sie auch auf der Kontaktkarte, beim Kartenkauf
und auf dem Ausdruck; mit `false` bleibt sie nur im Impressum.

**„Sag mir Bescheid“ (Termin-Nachricht):** Der Knopf öffnet ein Fenster mit zwei Wegen, je ein Knopf: die fertig geschriebene E-Mail an
Kerstin und das Kalender-Abo. Die E-Mail steht auf jedem Gerät zuerst (sie ist der Weg, der wirklich Bescheid gibt; der Kalender
meldet sich nicht von selbst). Alles Weitere
(Gmail, Outlook.com, Adresse und Text kopieren, Abo-Adresse für andere Kalender, Instagram, Facebook-Gruppe, RSS, Telefonnummer) liegt
unter „Andere Wege und Hilfe“.
- **Eingabefeld statt E-Mail:** in `src/event.json` unter `alert.endpoint` die Adresse eines Formular- oder Newsletter-Dienstes eintragen
  (nimmt JSON per POST an: `email`, `lang` und `future` – `true`, wenn jemand auch bei späteren Ausgaben Bescheid bekommen möchte).
  So sieht es dann aus: `…/?preview=signup` (die Vorschau sendet nichts). `alert.doubleOptIn: true` zeigt den Satz, dass die Adresse
  zuerst über einen Link bestätigt wird; nur so lassen, wenn der Dienst das auch tut.
- **WhatsApp:** `alert.whatsapp` mit einer Nummer samt Ländervorwahl blendet zusätzlich „Per WhatsApp“ ein. Nur eintragen, wenn Anfragen auf
  diesem Weg erwünscht sind.

**Kalender-Abo:** `soul-meets-heide.ics` enthält die bisherigen Ausgaben. Sobald in `event.json` ein `date` steht, erscheint Vol. III
automatisch bei allen, die den Kalender abonniert haben. Der RSS-Feed (`feed.xml`) bekommt dann ebenfalls einen eigenen Eintrag.

**Team, Film und DJs der Premiere:** `team.members` (Liste aus `{"role": "Bar", "name": "Vorname"}`) zeigt Namen im Abschnitt „Kerstin & Team“,
`team.film` nennt, wer den Aftermovie gedreht hat (solange leer, entfällt die Zeile), `history.vol1DJs` (Liste) die DJs der Premiere
im Line-up (solange leer, steht dort „Ausgewählte DJs der deutschen Soul-Szene“). Bitte nur Namen eintragen, deren Trägerinnen und Träger einverstanden sind.

**Anreise & Hotel:** Solange Vol. III offen ist, steht oben ein Kasten „Vol. III · noch offen“, darunter „So war es bisher“. Auf jeder Karte
steht vorn, wofür sie gilt (2026, 2025, „Bisher“ oder Vol. III). Sobald Ort, Hotel und Zeiten feststehen, die Karten in `tools/build.py`
(Abschnitt „ANREISE & HOTEL“) auf den neuen Stand bringen.

**Film und Clips:** Handys laden den Film in einer kleinen Fassung (`film-480.mp4`, rund 13 MB), sonst `film-720.mp4` oder `film-1080.mp4`.
`site.clipSeconds` ist die Länge des Story-Clips (`hero-loop-p.mp4`) für den Text im Fuß.

**Galerie:** `gallery.allowSave: true` zeigt „Dieses Bild speichern“ und teilt auf dem Handy das Bild selbst statt nur den Link.
**Bitte mit dem Fotografen abstimmen**; `false` schaltet beides ab.

**Preis-Orientierung:** `history.vol2EarlyBird` in `src/event.json` (zurzeit 49 – **bitte prüfen**, die Zahl stammt nur aus einer
privaten Kleinanzeige). Auf `null` setzen, um den Satz von der Seite zu nehmen.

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
  wird bei jedem Besuch erst nach Klick geladen; Facebook-Beiträge sind als Text gespiegelt (Facebook bietet für Gruppen keine Einbettung an).
- **Bewegung anhalten:** Schalter in der Kopfzeile (Rechner und Tablet), im Startbild, im Menü und in der Fußzeile. Bei „Bewegung reduzieren“
  im Gerät ist sie automatisch angehalten. Dann wächst die Scheibe nicht, der Film steht als ruhiger Block darunter, Lichtflecken und
  Einblendungen sind aus, und der Film startet erst nach einem eigenen Klick (mit Hinweis auf Ton und schnelle Lichtwechsel).
- **Direktlinks:** `?film=1` öffnet den Film, `?bild=a-2119b` ein Foto, `?alarm=1` das Fenster „Sag mir Bescheid“, `?calm=1` hält die Bewegung an,
  `?preview=onsale` zeigt den Vorverkauf, `?preview=signup` das Fenster mit Eingabefeld.
- **Auf dem Handy** ist die Seite kürzer: Der Zeitstrahl zeigt eine feste Auswahl von acht Fotos (alle 32 stehen in der Galerie), die Bilder
  eines Vol.-II-Kapitels liegen nebeneinander zum Wischen, die Fragen unter „Was dich erwartet“ und die Wege unter „Anreise“ klappen auf,
  das Inhaltsverzeichnis entfällt (es steht im Menü). Nur die Stimmen haben noch „Mehr Stimmen lesen“. Am Rechner ist alles offen.
- **Zeitstrahl:** Die Fotos stehen in der Reihenfolge ihrer Aufnahme (`ROWS` in `tools/build.py`; der Bau bricht ab, wenn die Reihenfolge nicht stimmt).
  Die Uhr zeigt immer die Zeit des Fotos, das gerade am meisten Platz auf dem Bildschirm einnimmt.
- **Drucken:** „Das Wichtigste drucken“ (oder Strg/Cmd + P) gibt drei ruhige Seiten mit Überblick, Anreise, Kontakt (mit Telefonnummer) und Kartenkauf aus (Schrift mindestens 9,5 Punkt). Der Knopf steht im Überblick und bei der Anreise.
- **Rechtstexte:** Impressum und Datenschutz liegen jetzt auf der Seite selbst (`tools/build.py`). Die Datenschutzerklärung beschreibt
  genau diesen Aufbau (keine Cookies, kein Tracking) – **bitte vor dem Livegang rechtlich prüfen lassen**.
- **Sprache:** Deutsch und Englisch; die Seite wählt nach Browsersprache, umschaltbar oben rechts (`?lang=en` erzwingt Englisch).
- **Suchmaschinen:** Solange die Seite als Vorschau läuft, ist sie auf „noindex“ gestellt (`src/event.json` → `site.noindex`).
- **Fotos:** Thomas Laukat (lauk.at). Die Ausschnitte lassen das alte Logo-Wasserzeichen der Originale bewusst weg.
- **Schriften:** Fraunces und Archivo, beide unter der SIL Open Font License (Lizenztexte in `site/assets/fonts/`).
