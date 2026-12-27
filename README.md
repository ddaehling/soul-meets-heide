# Website von Soul meets Heide

Statische Website für „Soul meets Heide“, Lüneburgs Soul Night. Sie kommt ohne Framework und ohne Build-Server aus:
HTML, CSS und JavaScript, dazu Schriften, Fotos und der Film, die alle im Projekt liegen.

**Vorschau:** https://ddaehling.github.io/soul-meets-heide/

## Zwei feste Regeln

**1. Fotos: nur Kerstins Auswahl.** Auf der Seite sind ausschließlich die 32 Fotos der Premiere zu sehen, die Kerstin ausgewählt hat
(Fotograf: Thomas Laukat), dazu Kerstins eigenes Porträt im Abschnitt „Kerstin Schütte und ihr Team“ (sie hat es am 27. Dezember 2026
selbst dazugegeben: `kerstin-schuette-soul-meets-heide.jpg` im Fotoordner). Es gibt keine Standbilder aus dem Film und keine anderen
Bilder, auch nicht im Vorschaubild für geteilte Links und nicht in den Story-Bildern. Der Film von Vol. II stammt ebenfalls aus Kerstins Material: Er läuft als Film, wenn
jemand ihn startet, und ein stummer Ausschnitt von zehn Sekunden läuft in der Platte des Startbilds (so gewünscht; abschaltbar mit
`hero.film: false` in `src/event.json`).
Ein neues Foto kommt nur dazu, wenn Kerstin es freigibt: Datei in den Fotoordner legen, in `tools/images.py` eintragen,
`python3 tools/images.py <Fotoordner>` ausführen, dann Bildunterschrift und Bildbeschreibung in `tools/build.py` (`CAP`) ergänzen.

**2. Text: Deutsch, und so, wie Kerstin und ihr Team reden.** Die Seite ist deutsch und startet immer deutsch, auch in einem Browser, der auf
Englisch eingestellt ist. Die englische Fassung gibt es nur über den Schalter „EN“ (oder `?lang=en`). Wie die Texte geschrieben sind, steht
unter „Schreibregeln“.

## Aufbau

| Ordner / Datei | Inhalt |
|---|---|
| `site/` | die fertige Seite (wird veröffentlicht) |
| `site/assets/css/main.css` | Gestaltung |
| `site/assets/js/main.js` | Interaktion (Startbild, Uhr im Zeitstrahl, Film, Galerie, Sprache, Ticketshop) |
| `src/event.json` | **Stand der nächsten Ausgabe**: Termin, Ort, Line-up, Vorverkauf an oder aus |
| `src/news.json` | **Kerstins Beiträge aus der Facebook-Gruppe** für den Abschnitt „Neues“ |
| `src/images.json`, `src/logo_data.json` | werden von den Werkzeugen erzeugt |
| `tools/build.py` | baut `site/index.html`, `impressum.html`, `datenschutz.html`, `404.html`, den Feed `feed.xml` und das Kalender-Abo `soul-meets-heide.ics`. Alle Texte stehen dort, jeweils deutsch und englisch |
| `tools/images.py` | erzeugt die Web-Bildgrößen aus Kerstins Fotos |
| `tools/build_logo.py` | baut die Logo-Dateien aus dem nachgezeichneten Entwurf |
| `tools/story.mjs` | erzeugt die drei Bilder „Für eure Story“ und das Vorschaubild für geteilte Links (braucht Node, `playwright-core` und Chrome; nur nötig, wenn sich die Motive ändern) |

## Schreibregeln

Es spricht das Team („wir“), angesprochen werden die Gäste mit „ihr“, so wie Kerstin in der Facebook-Gruppe schreibt.
Über Kerstin steht in der dritten Person nur, was belegt ist. Was sie selbst gesagt hat, steht wörtlich und mit Quelle da.

1. **Sagen, was ist.** Namen, Zahlen, Uhrzeiten, Orte. Was noch nicht feststeht, steht genau so da: „steht noch nicht fest“.
2. **Jede Angabe einmal**, an der Stelle, an der man sie sucht.
3. **Überschriften benennen den Inhalt** („Anreise, Hotel und Bus“). Slogans gibt es nicht.
4. **Die großen Sätze gehören den Gästen und Künstlern.** Zitate stehen wörtlich da und werden nicht geglättet.
5. **Verben statt Hauptwörter.** Ein Satz darf mit der Zeit oder dem Ort anfangen („Um 20 Uhr fuhr der Bus am Hotel ab“).
6. **Knöpfe sagen, was passiert** („Film ansehen“, „Tickets kaufen“). Bildunterschriften sagen, was auf dem Foto zu sehen ist.
7. **Weglassen:** Dreierlisten nur für den Klang; „nicht X, sondern Y“ und „mehr als nur“; Stakkato („Anreisen. Ankommen. Ausschlafen.“);
   Fragen, die sich gleich selbst beantworten; Schlusssätze mit Moral; Wertungswörter wie „unvergesslich“, „einzigartig“, „besonders“;
   Sätze, die sagen, wie sich jemand fühlen wird; denselben Gedanken zweimal.
8. **Gedankenstrich und Doppelpunkt** stehen nur, wo sie gebraucht werden: vor einer Aufzählung, einem Zitat, einer Adresse.
9. **Zwei Prüffragen:** Würde Kerstin den Satz so am Telefon sagen? Könnte er genauso auf der Seite einer anderen Party stehen? Dann fliegt er raus.
10. **Englisch** ist eine schlichte Übersetzung des deutschen Textes, mit kurzen Erklärungen für Gäste aus dem Ausland (Meilen, „the main station“).
    Die Abende heißen dort „Vol. I“ und „Vol. II“ oder „in 2025“, nicht „the first night“ oder „the two nights“ (das klingt nach einem Wochenend-Festival).
11. **Kein Amtsdeutsch.** Nicht „geben wir bekannt“, sondern „steht dann hier“ oder „schreiben wir hierhin“. Was von den bisherigen
    Abenden noch fehlt (Einlasszeiten, regulärer Preis, DJs der Premiere), steht einmal offen in der Zeile „Offen“ und verschwindet dort,
    sobald es in `src/event.json` eingetragen ist.
12. **Fragen selbst beantworten.** Auf „Wer kommt?“ antwortet die Seite mit einem eigenen Satz und schickt niemanden zu den Fotos, zu Google Maps
    oder zu bahn.de. Wo eine Angabe fehlt, steht das einmal ehrlich da. Ein Zitat ersetzt keine Antwort.
13. **Einleitungen erzählen vom Abend, nicht von der Seite.** Kein Satz erklärt, wie etwas sortiert ist oder wohin ein Link führt, wenn dort
    etwas über den Abend stehen kann.
14. **Was noch offen ist, steht gesammelt an einer Stelle** (Zeile „Offen“ im Überblick). Sonst höchstens einmal je Abschnitt.
    Was die Seite über die ersten beiden Abende nicht weiß (Einlasszeit, regulärer Preis, DJs der Premiere), lässt sie weg. Eine
    Liste „tragen wir noch nach“ lasen die Gäste beim Probelesen als Merkzettel, der nicht für sie bestimmt ist.
15. **Wer „wir“ sagt, erzählt von innen.** Die Seite berichtet nicht über die eigene Gastgeberin wie eine Zeitung („das sagt Kerstin Schütte
    im Film“), rät nicht („die meisten dürften …“) und erzählt keinen Film nach. Wie ein Abend war, sagen Kerstin (ihre eigenen Zeilen,
    siehe unten) und die Leute, die im Film sprechen, wörtlich. Wer im Film spricht, ist nicht belegt: Diese Sätze stehen deshalb nicht
    unter den Gästestimmen.
16. **Nichts behaupten, was sich nicht belegen lässt.** Zahlarten, Vertragspartner und Regeln bei einer Absage nennt die Seite erst,
    wenn Kerstin sie bestätigt hat. Bis dahin heißt es: „Der Vorverkauf lief über Eventim Light“ und „Welche Zahlarten es gibt, zeigt der Shop“.

Diese Regeln stammen aus einer Recherche dazu, woran Leserinnen und Leser maschinell geschriebene Texte erkennen
(Studien zu deutschen und englischen Texten, die Hinweise der Wikipedia, Listen von Lektorinnen und Textern).

## Häufige Änderungen

**Vorverkauf starten:** in `src/event.json` unter `event` das Feld `state` auf `"onsale"` setzen und
`date` (z. B. `"2027-10-16"`), `venue`, `city`, `doors`, `priceFrom`, `motto` und `lineup` füllen.
Zum Line-up gehören `live` (Act), `feat` (Namen hinter „mit“), `djs` (Liste), `about_de` / `about_en` (ein, zwei Sätze zum Act),
`cover` (Foto für die Plattenhülle, nur aus Kerstins Auswahl; ohne Foto bleibt die Hülle weiß), `coverPos` (Bildausschnitt, z. B. `"69% 50%"`)
und `listen` (Songtitel zum Reinhören, je `{"t": Titel, "q": Suchbegriff, "by": Interpret}`; `by` kann fehlen).
`priceNote_de` / `priceNote_en` setzen einen kurzen Zusatz hinter den Preis (z. B. „Early Bird bis 31. Mai“). Was fehlt, wird weggelassen.
Wie das aussieht, zeigt die Vorschau mit Beispieldaten: `…/?preview=onsale`.

**Vorverkaufsstart ankündigen:** `event.presaleStart` (z. B. `"2027-05-01"`) trägt den Tag in das Kalender-Abo und den RSS-Feed ein.

**Telefonnummer:** `event.phone` steht im Impressum. Mit `event.showPhone: true` erscheint sie auch im Überblick, auf der Kontaktkarte,
beim Kartenkauf, im Fuß und auf dem Ausdruck; mit `false` bleibt sie nur im Impressum.

**„Sagt mir Bescheid“:** Der Knopf öffnet ein Fenster mit der fertig geschriebenen E-Mail an Kerstin (ein Knopf), ihrer
Telefonnummer und einer Zeile mit Facebook-Gruppe und Instagram. Alles andere liegt hinter „Andere Wege“: Gmail und Outlook.com für
alle, die ihre E-Mails im Browser lesen, zwei Knöpfe, die Adresse und Text kopieren (für GMX, WEB.DE, T-Online und andere), das
Kalender-Abo (es meldet sich nicht von selbst) und die Adresse des RSS-Feeds. Das Fenster sagt, dass Kerstin die Adresse danach löscht
(so steht es im Datenschutz), und verlinkt den Datenschutz.
- **Eingabefeld statt E-Mail:** in `src/event.json` unter `alert.endpoint` die Adresse eines Formular- oder Newsletter-Dienstes eintragen
  (nimmt JSON per POST an: `email`, `lang` und `future`; `future` ist `true`, wenn jemand auch bei späteren Ausgaben Bescheid bekommen möchte).
  So sieht es dann aus: `…/?preview=signup` (die Vorschau sendet nichts). `alert.doubleOptIn: true` zeigt den Satz, dass die Adresse
  zuerst über einen Link bestätigt wird. Das nur so lassen, wenn der Dienst es auch tut.
- **WhatsApp:** `alert.whatsapp` mit einer Nummer samt Ländervorwahl blendet zusätzlich „Per WhatsApp“ ein. Nur eintragen, wenn Kerstin
  Anfragen auf diesem Weg bekommen möchte.

**Kerstins eigene Zeilen:** `words.vol2_de` (und `words.vol2_en`) erscheinen im Abschnitt „Back to Disco: der zweite Abend“, `words.host_de`
(und `words.host_en`) im Abschnitt „Kerstin Schütte und ihr Team“, jeweils als Zitat mit ihrem Namen. Solange die Felder leer sind, steht dort nichts.
Bitte nur eintragen, was Kerstin selbst geschrieben oder freigegeben hat. Mehrere Gäste des Probelesens haben sich genau das gewünscht:
zwei, drei Sätze von ihr dazu, wie der zweite Abend war.

**Einlass:** `event.doors` (z. B. `"19:00"`). Bleibt das Feld im Vorverkauf leer, steht bei Einlass „Uhrzeit folgt“.

**DJs der Premiere:** `history.vol1DJs` (Liste von Namen). Solange sie leer ist, steht im Line-up „Die Namen der DJs fehlen hier noch.“

**Was von den ersten beiden Abenden noch fehlt:** `history.vol2Regular` (regulärer Ticketpreis von Vol. II in Euro) und
`history.doors_de` / `history.doors_en` (ein Satz zu den Einlasszeiten, z. B. „Einlass war an beiden Abenden um 19 Uhr.“).
Solange diese Angaben oder die DJs der Premiere fehlen, nennt die Zeile „Offen“ im Überblick sie als noch nachzutragen.

**Kalender-Abo:** `soul-meets-heide.ics` enthält die bisherigen Ausgaben. Sobald in `event.json` ein `date` steht, erscheint Vol. III
bei allen, die den Kalender abonniert haben. Der RSS-Feed (`feed.xml`) bekommt dann ebenfalls einen eigenen Eintrag.

**Team, Film und DJs der Premiere:** `team.members` (Liste aus `{"role": "Bar", "name": "Vorname"}`) zeigt Namen im Abschnitt „Kerstin & Team“,
`team.film` nennt, wer den Aftermovie gedreht hat (solange das Feld leer ist, fehlt die Zeile), `history.vol1DJs` (Liste) die DJs der Premiere
im Line-up. Bitte nur Namen eintragen, deren Trägerinnen und Träger einverstanden sind. Die vier Fotos unter „Das Team“ tragen keine
Namen, weil nicht belegt ist, wer darauf zu sehen ist; neben Kerstins Namen steht deshalb kein Foto.

**Anreise & Hotel:** Solange Vol. III offen ist, steht oben ein Kasten mit allem, was noch nicht feststeht, darunter „So war es bei Vol. II“.
Vorn auf jeder Karte steht, wofür sie gilt (2026, 2025, „Bisher“ oder Vol. III). Sobald Ort, Hotel und Zeiten feststehen, die Karten in
`tools/build.py` (Abschnitt „ANREISE & HOTEL“) auf den neuen Stand bringen.

**Film:** Handys laden den Film in einer kleinen Fassung (`film-480.mp4`, rund 13 MB), sonst `film-720.mp4` oder `film-1080.mp4`.
In der Platte des Startbilds läuft ein stummer Ausschnitt (`hero-loop-l.mp4` quer, 1,6 MB; `hero-loop-p.mp4` hochkant, 0,9 MB). Er wird
erst geholt, wenn die Seite fertig geladen ist. Er läuft nicht, wenn die Animationen angehalten sind, wenn am Gerät „Bewegung
reduzieren“ oder der Datensparmodus eingestellt ist, ohne JavaScript und solange das Film-Fenster offen ist. Dann steht in der Platte
das Foto der Tanzfläche (22:12 Uhr), und unter dem Film-Knopf heißt es „Im Hintergrund: ein Foto von der Premiere 2025“.
Standbilder aus dem Film stehen nirgends als Fotos.

**Galerie:** `gallery.allowSave: true` zeigt „Dieses Bild speichern“ und teilt auf dem Handy das Foto selbst statt nur den Link.
Das steht auf `false`, **bis es mit dem Fotografen und mit Blick auf die abgebildeten Gäste abgestimmt ist** (auf den Fotos sind Gäste
gut zu erkennen, und ein weitergegebenes Foto lässt sich nicht zurückholen).

**Parken:** `event.parking_de` / `event.parking_en` (ein Satz). Solange das Feld leer ist, steht unter „Mit dem Auto“: „Wo man 2026 an
der Event-Fabrik parken konnte, tragen wir hier nach.“ Die Zeile bleibt auch im Vorverkauf stehen.

**Foto in Kerstins Abschnitt:** Über „Kerstin Schütte und ihr Team“ steht Kerstins Porträt, rund gefasst wie die Platte im Startbild.
Darunter steht ihr Name; einen anderen Text trägt man in `words.hostPhoto_de` / `words.hostPhoto_en` in `src/event.json` ein.
Ein anderes Porträt: die Datei im Fotoordner ersetzen (gleicher Name) oder in `tools/images.py` unter `PORTRAITS` eintragen, dann
`python3 tools/images.py <Fotoordner> --nur-portraet` und `python3 tools/build.py`. Das Porträt gehört nicht zur Galerie der Premiere.
Wer es aufgenommen hat, ist nicht vermerkt; falls ein Bildnachweis nötig ist, gehört er in die Bildunterschrift.

**Preis zur Orientierung:** `history.vol2EarlyBird` in `src/event.json` (zurzeit 49, **bitte prüfen**: die Zahl stammt nur aus einer
privaten Kleinanzeige). Auf `null` setzen, um den Satz von der Seite zu nehmen.

**Neuer Beitrag unter „Neues“:** in `src/news.json` oben in `posts` einen Eintrag ergänzen
(Datum, Kerstins Text im Wortlaut, englische Übersetzung, Link zum Facebook-Beitrag).

**Danach:** `python3 tools/build.py` ausführen und die Änderung zu GitHub pushen. Man kann die JSON-Datei auch direkt auf github.com
bearbeiten, dann wird die Seite von selbst neu gebaut und veröffentlicht.

## Lokal ansehen

```bash
python3 tools/build.py
python3 -m http.server 8765 --directory site
```

## Hinweise

- **Datenschutz:** Die Seite lädt nichts von Dritten, bevor Besucher es wollen. Der Shop von Eventim Light wird bei jedem Besuch erst
  nach einem Klick geladen. Die Facebook-Beiträge stehen als Text auf der Seite, weil Facebook für Gruppen keine Einbettung anbietet.
- **Startbild:** Im runden Fenster liegt zuerst ein Foto der Premiere (die Tanzfläche), darüber blendet der stumme Ausschnitt aus dem Film
  ein. Beim Scrollen öffnet sich die Platte zur Film-Bühne. Als Foto eignen sich nur Querformate mit vielen Leuten: Auf dem Handy ist im
  runden Fenster bloß die Bildmitte zu sehen, und das untere Viertel verdecken die Hügel. Einzelne Gesichter und Schrift werden dort
  angeschnitten (`SLIDE_BASE` in `tools/build.py`). Die Platte ist die Sonne über der Heide, wie im Logo. Die Sonnenstrahlen sind im
  Startbild Lichtbahnen, die nach außen breiter werden und auslaufen; als kurze Keile wie im Logo wirkten sie dort wie Zacken.
- **Schriftgrößen:** Fließtext, Links und Knöpfe sind mindestens 16 px groß, Beschriftungen in Großbuchstaben mindestens 15 px, die Schrift
  in den gezeichneten Grafiken (Ticket, Plattenhüllen) mindestens 14 px. Was man antippen kann, ist mindestens 44 px hoch.
- **Kartenkauf:** Solange es keine Tickets gibt, steht „So läuft der Kartenkauf“ neben dem Text des Abschnitts „Tickets“ (auf dem Handy
  zugeklappt, auf Englisch offen). Das gezeichnete Ticket und die dritte Plattenhülle erscheinen erst im Vorverkauf.
- **Zugzeiten nachts:** Die Abfahrten unter „Nachts zurück“ (RB 31 ab Bardowick nach Hamburg um 1:40, 2:40 und 3:36 Uhr, nach Lüneburg um
  1:17, 2:17 und 3:17 Uhr, jeweils in den Nächten auf Samstag und Sonntag) stammen aus dem Aushangfahrplan des Bahnhofs Bardowick,
  gültig ab 13. Dezember 2026 (`https://www.bahnhof.de/downloads/schedule/Regeltafel_402.pdf`). Bitte nach jedem Fahrplanwechsel im
  Dezember prüfen und in `tools/build.py` (Zeile „Nachts zurück“) anpassen.
- **Zweiter Abend:** Solange Kerstin keine eigenen Zeilen geschrieben hat (`words.vol2_de`), steht dort ihr Facebook-Beitrag vom
  17. Oktober 2026 aus `src/news.json`; unter „Neues“ erscheint er deshalb nicht noch einmal. Zu jeder Stimme aus dem Film führt ein
  Link an die Stelle im Film. Dass es Maultaschen aus der Pfanne gab, zeigt der Film (Stand mit Schild, 0:09).
- **Zurück-Taste:** Film, Galerie, Menü und das Fenster „Sagt mir Bescheid“ legen beim Öffnen einen Eintrag im Verlauf an. „Zurück“
  (am iPhone das Wischen vom linken Rand) schließt deshalb das Fenster, statt die Seite zu verlassen.
- **Enge Fenster und große Schrift:** Passt der Text des Startbilds nicht ins Fenster (sehr niedrige Fenster, stark vergrößerte Schrift),
  wächst das Startbild mit dem Text, statt Zeilen wegzulassen (dann ohne die Fahrt in die Platte). Passt die Kopfzeile nicht in die Breite,
  gibt sie Stufe für Stufe Platz frei: Menüknopf statt Leiste, Zeichen statt Wörter.
- **Uhr über den Fotos:** Auf Handy und Tablet zeigt sie die erste Uhrzeit, die unter ihr zu lesen ist, und läuft beim Scrollen nur vorwärts.
- **Animationen anhalten:** Schalter im Startbild (ein Knopf mit Worten; auf dem Handy ein runder Knopf mit Pausenzeichen neben der
  Statuszeile), in der Kopfzeile (ein Zeichen, sobald das Startbild aus dem Blick ist), oben im Menü und im Fuß. Er hält auch den Film
  in der Platte an. Ist am Gerät „Bewegung reduzieren“
  eingestellt, sind sie von selbst angehalten. Dann wächst die Scheibe nicht, der Film in der Platte läuft nicht, der Film steht als ruhiger Block
  darunter, Lichtflecken und Einblendungen sind aus, und der Film startet erst nach einem eigenen Klick (mit Hinweis auf Ton und schnelle
  Lichtwechsel).
- **Direktlinks:** `?film=1` öffnet den Film, `?bild=2119b` ein Foto, `?alarm=1` das Fenster „Sagt mir Bescheid“, `?calm=1` hält die
  Animationen an, `?lang=en` zeigt die englische Fassung, `?preview=onsale` den Vorverkauf, `?preview=signup` das Fenster mit Eingabefeld.
- **Auf dem Handy** ist die Seite kürzer: Der Zeitstrahl zeigt eine feste Auswahl der Fotos (alle 32 stehen in der Galerie), die Fragen
  unter „Was euch erwartet“ und die Wege unter „Anreise“ klappen auf, das Inhaltsverzeichnis entfällt (es steht im Menü). Nur die Stimmen
  haben „Mehr Stimmen lesen“. Am Rechner ist alles offen.
- **Zeitstrahl:** Die Fotos stehen in der Reihenfolge ihrer Aufnahme (`ROWS` in `tools/build.py`; der Bau bricht ab, wenn die Reihenfolge
  nicht stimmt). Die Uhr zeigt die Zeit des Fotos, das gerade am meisten Platz auf dem Bildschirm einnimmt.
- **Drucken:** „Das Wichtigste drucken“ (oder Strg/Cmd + P) gibt drei Seiten mit Überblick, Anreise, Kontakt und Kartenkauf aus
  (Schrift mindestens 9,5 Punkt). Der Knopf steht im Überblick und bei der Anreise.
- **Rechtstexte:** Impressum und Datenschutz liegen auf der Seite selbst (`tools/build.py`). Die Datenschutzerklärung beschreibt genau
  diesen Aufbau (keine Cookies, kein Tracking). **Bitte vor dem Livegang rechtlich prüfen lassen.**
- **Suchmaschinen:** Solange die Seite als Vorschau läuft, ist sie auf „noindex“ gestellt (`src/event.json` → `site.noindex`).
- **Fotos:** Thomas Laukat (lauk.at). Die Originale tragen einen weißen Rand und unten rechts das bisherige Logo; die Seite zeigt Ausschnitte
  ohne beides und nennt den Fotografen im Text.
- **Schriften:** Fraunces und Archivo, beide unter der SIL Open Font License (Lizenztexte in `site/assets/fonts/`).
