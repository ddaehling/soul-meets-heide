#!/usr/bin/env python3
"""Baut site/index.html aus den Inhalten in src/ (event.json, news.json, images.json, logo_data.json).

Aufruf:  python3 tools/build.py
Texte stehen zweisprachig in dieser Datei: jeweils (Deutsch, Englisch).
"""
import json, math, os, html, datetime, random, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "site", "index.html")
load = lambda n: json.load(open(os.path.join(SRC, n), encoding="utf-8"))
IMG, LOGO, EVENT, NEWS = load("images.json"), load("logo_data.json"), load("event.json"), load("news.json")
VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")

esc = lambda s: html.escape(str(s), quote=True)


def en(text):
    """Attribut mit der englischen Fassung (wird per JS eingesetzt)."""
    return f' data-en="{esc(text)}"'


def T(tag, de, en_, cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f"<{tag}{c}{attrs}{en(en_)}>{de}</{tag}>"


# ------------------------------------------------------------------ Bilder
def img(kind, pid, sizes, alt, alt_en, lazy=True, extra=""):
    m = IMG[kind][pid]
    folder, prefix = ("photos", "p") if kind == "photos" else ("film", "")
    base = f"assets/img/{folder}/{prefix}{pid}"
    srcset = ", ".join(f"{base}-{w}.webp {w}w" for w in m["sizes"])
    mid = [w for w in m["sizes"] if w <= 1100][0]
    load_ = ' loading="lazy" decoding="async"' if lazy else ' decoding="async" fetchpriority="high"'
    return (f'<img src="{base}-{mid}.webp" srcset="{srcset}" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" '
            f'alt="{esc(alt)}" data-en-alt="{esc(alt_en)}"{load_}{extra}>')


# ------------------------------------------------------------------ Icons
I = {
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5Z"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "ext": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M8 16 18 6M9 6h9v9"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15L6 16Zm4 4.2a2.2 2.2 0 0 0 4 0"/></svg>',
    "ticket": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M4 8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4V8Zm10-2v12"/></svg>',
    "pin": '<svg viewBox="0 0 24 24"><path d="M12 21s-6.5-5.7-6.5-11A6.5 6.5 0 0 1 12 3.5 6.5 6.5 0 0 1 18.5 10c0 5.3-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.4"/></svg>',
    "bed": '<svg viewBox="0 0 24 24"><path d="M3 18v-6.5A2.5 2.5 0 0 1 5.5 9h13a2.5 2.5 0 0 1 2.5 2.5V18M3 15h18M6 9V6.5A1.5 1.5 0 0 1 7.5 5h9A1.5 1.5 0 0 1 18 6.5V9M3 18v1.5M21 18v1.5"/></svg>',
    "bus": '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="13" rx="3"/><path d="M4 11h16M8 17v2.5M16 17v2.5"/><circle cx="8" cy="14" r=".6"/><circle cx="16" cy="14" r=".6"/></svg>',
    "tix": '<svg viewBox="0 0 24 24"><path d="M4 8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4V8Z"/><path d="M14 6v12" stroke-dasharray="2 2.5"/></svg>',
    "disc": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.6"/><path d="M12 6.2a5.8 5.8 0 0 1 5.8 5.8"/></svg>',
    "mail": '<svg viewBox="0 0 24 24"><rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="m4.5 7.5 7.5 6 7.5-6"/></svg>',
    "share": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 15V4m0 0L8 8m4-4 4 4M6 12v6.5A1.5 1.5 0 0 0 7.5 20h9a1.5 1.5 0 0 0 1.5-1.5V12"/></svg>',
    "cal": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M5 6.5h14a1.5 1.5 0 0 1 1.5 1.5v10.5A1.5 1.5 0 0 1 19 20H5a1.5 1.5 0 0 1-1.5-1.5V8A1.5 1.5 0 0 1 5 6.5ZM8 4v4m8-4v4M3.5 11h17"/></svg>',
    "grid": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 20.5s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 8a4.3 4.3 0 0 1 7.5 2.5c0 5.4-7.5 10-7.5 10Z"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4 6a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-5.2L7 21v-4a3 3 0 0 1-3-3V6Z"/></svg>',
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M22 12a10 10 0 1 0-11.56 9.88v-6.99H7.9V12h2.54V9.8c0-2.5 1.49-3.89 3.78-3.89 1.09 0 2.24.2 2.24.2v2.46h-1.26c-1.24 0-1.63.77-1.63 1.56V12h2.78l-.44 2.89h-2.34v6.99A10 10 0 0 0 22 12Z"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.2" cy="6.8" r="1.2" fill="currentColor"/></svg>',
}



def ico(name, px=18):
    """Icon mit fester Größe (für Textlinks)."""
    return I[name].replace("<svg", f'<svg width="{px}" height="{px}"', 1)


EV = EVENT["event"]
SITE = EVENT.get("site", {"url": "", "noindex": False})
ROBOTS = '\n<meta name="robots" content="noindex">' if SITE.get("noindex") else ""
MAIL = EV["contact"]
FB, IG = EV["facebookGroup"], EV["instagram"]
MAILTO_DE = ("mailto:" + MAIL + "?subject=" + "Termin-Alarm%20Soul%20meets%20Heide%20Vol.%20III" + "&body=" +
             "Hallo%20Kerstin%2C%0A%0Abitte%20gebt%20mir%20Bescheid%2C%20sobald%20der%20Termin%20und%20der%20Vorverkauf%20f%C3%BCr%20Soul%20meets%20Heide%20Vol.%20III%20feststehen.%0A%0AViele%20Gr%C3%BC%C3%9Fe")
MAILTO_EN = ("mailto:" + MAIL + "?subject=" + "Date%20alert%20Soul%20meets%20Heide%20Vol.%20III" + "&body=" +
             "Hi%20Kerstin%2C%0A%0Aplease%20let%20me%20know%20as%20soon%20as%20the%20date%20and%20ticket%20sales%20for%20Soul%20meets%20Heide%20Vol.%20III%20are%20announced.%0A%0ABest%20wishes")

# ------------------------------------------------------------------ Logo-Bausteine
WORD = LOGO["word"]            # Buchstaben der Wortmarke (Masterkoordinaten)


def first_x(d):
    m = re.match(r"M\s*([-\d.]+)", d)
    return float(m.group(1)) if m else 0


WORD_SORTED = sorted(WORD, key=first_x)
WORD_VB = "52 886 1160 228"
ICON_VB_ = "239 288 768 768"
SPRITE = (
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
    f'<symbol id="smh-word" viewBox="{WORD_VB}"><path fill="currentColor" d="{" ".join(WORD)}"/></symbol>'
    f'<symbol id="smh-icon" viewBox="{ICON_VB_}">{{ICON_INNER}}</symbol>'
    '</defs></svg>'
)
ICON_VB = "239 288 768 768"


def icon_use(cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 768 768" aria-hidden="true"><use href="#smh-icon" width="768" height="768"/></svg>'


def icon_svg(cls="ico", junipers=True):
    c = LOGO["colors"]
    cx, cy = LOGO["center"]
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for r in (210, 277, 343))
    uid = "i" + str(random.randint(1000, 9999))
    jun = f'<path fill="{c["night"]}" d="{" ".join(LOGO["jun"])}"/>' if junipers else ""
    return (f'<svg class="{cls}" viewBox="{ICON_VB}" aria-hidden="true"><defs><clipPath id="{uid}c"><circle cx="623" cy="672" r="384"/></clipPath>'
            f'<clipPath id="{uid}h"><path d="{LOGO["clip"]}"/></clipPath></defs><g clip-path="url(#{uid}c)">'
            f'<rect x="200" y="250" width="860" height="860" fill="{c["night"]}"/><g clip-path="url(#{uid}h)">'
            f'<g fill="none" stroke="{c["orchid"]}" stroke-width="26">{rings}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="135" fill="{c["pink"]}"/><circle cx="{cx}" cy="{cy}" r="27" fill="{c["night"]}"/></g>'
            f'<rect x="200" y="842" width="860" height="260" fill="{c["hillF"]}"/>'
            f'<path fill="{c["hillR"]}" d="{" ".join(LOGO["hillA"])}"/><path fill="{c["hillL"]}" d="{" ".join(LOGO["hillB"])}"/>'
            f'<path fill="{c["hillF"]}" d="{" ".join(LOGO["hillC"])}"/>{jun}</g></svg>')


SPRITE = SPRITE.replace("{ICON_INNER}", re.sub(r"^<svg[^>]*>|</svg>$", "", icon_svg("x", False)))


def word_use(cls="word"):
    return f'<svg class="{cls}" viewBox="0 0 1160 228" aria-hidden="true"><use href="#smh-word" width="1160" height="228"/></svg>'


def hero_word():
    paths = "".join(f'<path class="ltr" style="--i:{i};--tilt:{(-1) ** i * 5}" d="{d}"/>' for i, d in enumerate(WORD_SORTED))
    return f'<svg viewBox="{WORD_VB}" aria-hidden="true" fill="currentColor">{paths}</svg>'


def rays_svg():
    out = []
    for i, a in enumerate([12.5, 36.75, 59.5, 90, 120.5, 143.25, 167.5]):
        r = math.radians(a)
        ux, uy = math.cos(r), -math.sin(r)
        px, py = -uy, ux
        r0, r1, w = 378, 512, 30
        b = (ux * r0, uy * r0)
        tip = (ux * r1, uy * r1)
        out.append(f'<path style="--i:{i}" d="M{b[0] + px * w / 2:.1f},{b[1] + py * w / 2:.1f}L{tip[0]:.1f},{tip[1]:.1f}L{b[0] - px * w / 2:.1f},{b[1] - py * w / 2:.1f}Z"/>')
    R, q, y = 36, 7, -566
    star = f'M0,{y - R}Q{q},{y - q} {R},{y}Q{q},{y + q} 0,{y + R}Q{-q},{y + q} {-R},{y}Q{-q},{y - q} 0,{y - R}Z'
    out.append(f'<path style="--i:7" d="{star}"/>')
    return f'<svg class="hero__rays" viewBox="-600 -640 1200 760" aria-hidden="true">{"".join(out)}</svg>'


def record_svg():
    rings = "".join(f'<circle r="{r}"/>' for r in (194, 243.5, 293, 342.5))
    return (f'<svg viewBox="-352 -352 704 704" aria-hidden="true"><circle r="349" fill="none" stroke="#1A032C" stroke-width="7"/>'
            f'<g fill="none" stroke="#C64AA5" stroke-width="9" opacity=".5">{rings}</g>'
            f'<circle r="352" fill="none" stroke="#FDD174" stroke-width="2.5" opacity=".7"/></svg>')


def stars():
    rnd = random.Random(11)
    out = []
    for i in range(46):
        x, y = rnd.uniform(2, 98), rnd.uniform(3, 52) ** 1.0
        s = rnd.choice([1.5, 2, 2, 2.5, 3])
        spark = i % 9 == 0
        out.append(f'<i{" class=spark" if spark else ""} style="--x:{x:.1f}%;--y:{y:.1f}%;--s:{s}px;--o:{rnd.uniform(.35, .95):.2f};--d:{rnd.uniform(2.4, 5.5):.1f}s;--dl:-{rnd.uniform(0, 5):.1f}s"></i>')
    return "".join(out)


JUN = " ".join(LOGO["jun"])
HILLS = f'''<svg viewBox="0 0 1600 560" aria-hidden="true">
<defs>
<pattern id="hth" width="38" height="30" patternUnits="userSpaceOnUse" patternTransform="rotate(-8)"><g fill="#FFD3EC"><circle cx="5" cy="6" r="1.6"/><circle cx="19" cy="3" r="1.1"/><circle cx="30" cy="11" r="1.5"/><circle cx="12" cy="17" r="1.2"/><circle cx="25" cy="23" r="1.6"/><circle cx="34" cy="26" r="1"/><circle cx="3" cy="25" r="1.2"/></g></pattern>
<linearGradient id="hg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D75BAE"/><stop offset="1" stop-color="#A63A9B"/></linearGradient>
<linearGradient id="hg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9A2F9E"/><stop offset="1" stop-color="#75208A"/></linearGradient>
<linearGradient id="hg3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F1583"/><stop offset="1" stop-color="#4A0D66"/></linearGradient>
<linearGradient id="hg4" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A0D66"/><stop offset="1" stop-color="#3D0A55"/></linearGradient>
</defs>
<g class="lyr"><path id="hp1" fill="url(#hg1)" d="M-40,210C120,150 300,118 480,150C660,182 760,214 940,150C1100,94 1300,60 1440,84C1520,98 1590,120 1640,140V560H-40Z"/><use href="#hp1" fill="url(#hth)" opacity=".34"/>
<g fill="#2B0745"><g transform="translate(262,-646)"><path d="{JUN}"/></g><g transform="translate(1246,150) scale(-.62,.62) translate(-940,-822)"><path d="{JUN}"/></g></g></g>
<g class="lyr"><path id="hp2" fill="url(#hg2)" d="M-40,262C140,204 320,212 520,266C700,314 860,304 1040,252C1220,200 1420,212 1640,266V560H-40Z"/><use href="#hp2" fill="url(#hth)" opacity=".24"/>
<g fill="#22043A"><g transform="translate(330,238) scale(.78) translate(-940,-822)"><path d="{JUN}"/></g></g></g>
<g class="lyr"><path id="hp3" fill="url(#hg3)" d="M-40,356C200,298 420,340 660,368C900,396 1160,322 1640,350V560H-40Z"/><use href="#hp3" fill="url(#hth)" opacity=".16"/></g>
<g class="lyr"><path fill="url(#hg4)" d="M-40,456C260,410 560,456 860,434C1160,412 1400,448 1640,428V560H-40Z"/></g>
</svg>'''

# ------------------------------------------------------------------ Zeitstrahl
CAP = {  # id: (Bildunterschrift de, en, Alt de, Alt en)
    "1816": ("Das Licht geht an. Noch ist der Saal leer – aber er weiß schon, was kommt.", "The lights come on. The room is still empty — but it already knows what’s coming.", "Pinkes Neonschild „Let’s Dance!“ an einer lila angestrahlten Wand", "Pink neon sign reading “Let’s Dance!” on a purple-lit wall"),
    "1832": ("Sekt kalt stellen. Gleich geht’s los.", "Bubbles on ice. Almost time.", "Zwei Frauen stellen Flaschen in einen Sektkühler, davor lila Luftballons", "Two women putting bottles into a champagne cooler, purple balloons in front"),
    "1915": ("Die Hausordnung.", "House rules.", "Rotes Neonschild „Follow the call of the discoball“ an einer dunklen Wand", "Red neon sign reading “Follow the call of the discoball” on a dark wall"),
    "1916": ("Ankommen. Mantel auf, Lächeln an.", "Arriving. Coat open, smile on.", "Ein Gast mit Hut öffnet lachend seinen Mantel", "A guest in a hat opens his coat, laughing"),
    "1920": ("Derselbe Ruf, noch einmal in Lila.", "The same call, once more in purple.", "Neonschild „Follow the call of the discoball“ in pinkem Licht", "Neon sign “Follow the call of the discoball” in pink light"),
    "2005": ("Das erste Selfie vor der Blumenwand.", "First selfie at the flower wall.", "Zwei Gäste lachen in ein Handy, im Hintergrund eine pinke Blumenwand", "Two guests laughing into a phone in front of a pink flower wall"),
    "2022": ("Am Pult wird schon gelacht.", "Laughter at the decks already.", "Zwei Männer lachen am DJ-Pult", "Two men laughing at the DJ booth"),
    "2036": ("Festhalten, was sich nicht festhalten lässt.", "Trying to capture what can’t be captured.", "Eine Frau filmt mit dem Handy, hinter ihr ein Mann mit Hut", "A woman filming with her phone, a man in a hat behind her"),
    "2055": ("Der Kreis geht auf.", "The circle opens.", "Schwarz-Weiß: ein Tänzer im Kopfstand, die Gäste stehen im Kreis und filmen", "Black and white: a dancer in a headstand, guests in a circle around him"),
    "2059": ("Der DJ dreht auf.", "The DJ turns it up.", "DJ mit Kopfhörern am Mischpult, dahinter die Gäste", "DJ with headphones at the mixer, guests behind him"),
    "2114": ("Regler hoch.", "Faders up.", "Nahaufnahme eines leuchtenden DJ-Mischpults", "Close-up of a glowing DJ mixer"),
    "2115": ("Auf uns.", "Here’s to us.", "Zwei Frauen Arm in Arm, eine hält ein Weinglas", "Two women arm in arm, one holding a glass of wine"),
    "2116": ("Mittendrin.", "Right in the middle of it.", "Schwarz-Weiß: eine Frau lacht mitten in der tanzenden Menge", "Black and white: a woman laughing in the middle of the dancing crowd"),
    "2117": ("Dieses Gesicht, wenn dein Lied kommt.", "That face when your song comes on.", "Ein Paar tanzt strahlend in magentafarbenem Licht", "A couple dancing and beaming in magenta light"),
    "2119": ("Fächer raus – es wird warm.", "Fans out — it’s getting warm.", "Eine Frau mit Fächer lacht auf der Tanzfläche", "A woman with a hand fan laughing on the dance floor"),
    "2119b": ("Manche sehen sich nur einmal im Jahr. Dann aber richtig.", "Some only meet once a year. And then they mean it.", "Schwarz-Weiß: zwei Frauen umarmen sich innig in der Menge", "Black and white: two women hugging tightly in the crowd"),
    "2207": ("Kein Platz mehr auf der Tanzfläche. Genau richtig.", "No room left on the floor. Just right.", "Volle Tanzfläche in buntem Licht, eine Frau im weißen Kleid tanzt", "A packed dance floor in coloured light, a woman in a white dress dancing"),
    "2207b": ("Arme hoch.", "Hands up.", "Tanzende Frauen in blauem Licht", "Women dancing in blue light"),
    "2212": ("Der Saal leuchtet.", "The room is glowing.", "Blick über die volle Tanzfläche mit Lichtsternen und bunten Strahlen", "View across the packed dance floor with starbursts of coloured light"),
    "2217": ("Alle singen mit.", "Everybody sings along.", "Schwarz-Weiß: eine Gruppe singt ausgelassen neben dem DJ-Pult", "Black and white: a group singing along next to the DJ booth"),
    "2302": ("D-Train betritt die Bühne.", "D-Train takes the stage.", "Bühne mit Discokugel und Banner, D-Train singt, davor das Publikum", "Stage with mirror ball and banner, D-Train singing, the crowd in front"),
    "2309": ("Hautnah. So nah kommt man einer Legende selten.", "Up close. You rarely get this near to a legend.", "D-Train mit Mikrofon vor blauem Vorhang", "D-Train with a microphone in front of a blue curtain"),
    "2319": ("Peace, Lüneburg.", "Peace, Lüneburg.", "D-Train zeigt das Peace-Zeichen über den Köpfen des Publikums", "D-Train giving the peace sign above the heads of the crowd"),
    "2331": ("Die Bühne sieht, was wir fühlen.", "The stage sees what we feel.", "Schwarz-Weiß: Blick von der Bühne auf jubelnde Gäste", "Black and white: view from the stage onto cheering guests"),
    "0016": ("Nach der Show: Autogramme statt Abgang.", "After the show: autographs, not a quick exit.", "Schwarz-Weiß: D-Train gibt Autogramme, Gäste fotografieren", "Black and white: D-Train signing autographs while guests take photos"),
    "0019": ("Noch eins fürs Handy.", "One more for the phone.", "Ein Gast fotografiert mit dem Handy eine Besucherin mit D-Train", "A guest photographing a visitor with D-Train on his phone"),
    "0019b": ("Ein Foto für die Ewigkeit.", "One for the album.", "Eine Besucherin und D-Train lachen in eine Handykamera", "A visitor and D-Train laughing into a phone camera"),
    "0057": ("Blick vom DJ-Pult.", "View from the decks.", "Zwei DJs von hinten, davor die Tanzfläche im Licht der Discokugel", "Two DJs from behind, the dance floor in mirror-ball light beyond"),
    "0057b": ("Kurz vor eins. Niemand denkt ans Gehen.", "Almost one a.m. Nobody is thinking of leaving.", "Zwei DJs von hinten, tanzende Gäste im Licht der Discokugel", "Two DJs from behind, guests dancing in mirror-ball light"),
    "0057c": ("Die Tanzfläche gibt nicht nach.", "The floor won’t let up.", "DJ-Pult, dahinter tanzende Gäste vor der Bühne", "DJ booth with guests dancing in front of the stage"),
    "0058": ("Wer legt als Nächster auf?", "Who’s on next?", "Zwei DJs am Pult, einer zeigt lachend auf den anderen", "Two DJs at the decks, one pointing at the other and laughing"),
    "0058b": ("Letzte Platte? Noch lange nicht.", "Last record? Not even close.", "Zwei DJs lachen am Pult in lila Licht", "Two DJs laughing at the decks in purple light"),
}
CH = {1: ("Ankommen", "Arriving"), 2: ("Warm-up", "Warm-up"), 3: ("Tanzfläche", "Dance floor"), 4: ("Live: D-Train", "Live: D-Train"), 5: ("Nach Mitternacht", "After midnight")}
# Reihen: (Kapitel, Layout, [(id, optionale Darstellung)])
ROWS = [
    (1, "duop", [("1816", {}), ("1832", {})]),
    (1, "full", [("1915", {})]),
    (1, "solo", [("1916", {})]),
    (2, "mixr", [("2005", {}), ("2022", {})]),
    (2, "full", [("2055", {})]),
    (2, "solor", [("2059", {"ar": "16/11", "pos": "30% 40%"})]),
    (3, "duo", [("2114", {}), ("2117", {})]),
    (3, "full", [("2119b", {})]),
    (3, "mixr", [("2207", {}), ("2207b", {"ar": "4/5", "pos": "58% 50%"})]),
    (3, "full", [("2212", {})]),
    (4, "full", [("2302", {})]),
    (4, "mixl", [("2309", {"ar": "4/5", "pos": "34% 50%"}), ("2319", {})]),
    (4, "full", [("2331", {})]),
    (5, "duo", [("0016", {}), ("0019b", {})]),
    (5, "full", [("0057b", {})]),
    (5, "solor", [("0058b", {})]),
]
RANGE = {1: "18:16 – 19:16", 2: "20:05 – 20:59", 3: "21:14 – 22:12", 4: "23:02 – 23:31", 5: "00:16 – 00:58"}
SIZES = {"full": "(min-width:1000px) 72vw, 92vw", "duo": "(min-width:1000px) 36vw, 92vw", "duop": "(min-width:1000px) 27vw, 46vw",
         "mixr": "(min-width:1000px) 44vw, 92vw", "mixl": "(min-width:1000px) 44vw, 92vw", "solo": "(min-width:1000px) 36vw, 72vw", "solor": "(min-width:1000px) 46vw, 92vw"}


def tmin(pid):
    h, m = int(pid[:2]), int(pid[2:4])
    return h * 60 + m + (1440 if h < 12 else 0)


def tlabel(pid):
    return f"{pid[:2]}:{pid[2:4]}"


def moment(pid, ch, layout, opt):
    m = IMG["photos"][pid]
    cap, cap_en, alt, alt_en = CAP[pid]
    ar = opt.get("ar", f'{m["w"]}/{m["h"]}')
    pos = f';--pos:{opt["pos"]}' if "pos" in opt else ""
    return (f'<figure class="m reveal" data-t="{tmin(pid)}" data-ch="{esc(CH[ch][0])}" data-ch-en="{esc(CH[ch][1])}" style="--c1:{m["c1"]};--c2:{m["c2"]}">'
            f'<button class="m__pic" type="button" data-lb="{pid}" style="--ar:{ar}{pos}" aria-label="{esc("Foto vergrößern: " + alt)}" data-en-aria-label="{esc("Enlarge photo: " + alt_en)}">'
            f'{img("photos", pid, SIZES[layout], alt, alt_en)}</button>'
            f'<figcaption><time>{tlabel(pid)}</time><span{en(cap_en)}>{cap}</span></figcaption></figure>')


def timeline():
    out, last = [], 0
    for ch, layout, items in ROWS:
        if ch != last:
            out.append(f'<header class="chapter reveal"><b{en("Chapter " + str(ch))}>Kapitel {ch}</b><h3{en(CH[ch][1])}>{CH[ch][0]}</h3><span>{RANGE[ch]}</span></header>')
            last = ch
        out.append(f'<div class="row row--{layout}">' + "".join(moment(pid, ch, layout, opt) for pid, opt in items) + "</div>")
    return "\n".join(out)


GALLERY = [{"id": pid, "time": tlabel(pid), "de": CAP[pid][0], "en": CAP[pid][1], "sizes": IMG["photos"][pid]["sizes"], "max": IMG["photos"][pid]["sizes"][0]} for pid in IMG["photos"]]

STRIP = [  # Standbilder aus dem Film (Vol. II)
    ("neon-music", "Neonschild „The music sounds better with you“", "Neon sign “The music sounds better with you”"),
    ("entrance", "Gäste kommen am beleuchteten Eingang der Event-Fabrik an", "Guests arriving at the lit entrance of the Event-Fabrik"),
    ("decks", "Hand am Plattenteller eines DJ-Pults", "A hand on the platter of a DJ deck"),
    ("captain", "Ein DJ in weißer Kapitänsuniform tanzt auf der Bühne", "A DJ in a white captain’s uniform dancing on stage"),
    ("stage", "The British Collective singen auf der Bühne", "The British Collective singing on stage"),
    ("hat", "Eine Besucherin mit Hut strahlt im Publikum", "A guest in a hat beaming in the crowd"),
    ("trio", "The British Collective zu dritt am Bühnenrand", "The British Collective, three singers at the front of the stage"),
    ("shoes", "Glitzernde Sneaker auf der Tanzfläche", "Sparkling sneakers on the dance floor"),
    ("arms", "Tanzende Gäste mit erhobenen Armen", "Dancing guests with their arms in the air"),
    ("neon-call", "Neonschild „Follow the call of the discoball“ neben Discokugeln", "Neon sign “Follow the call of the discoball” next to mirror balls"),
]


def strip():
    return "".join(f'<button class="strip__item" type="button" data-film aria-label="{esc("Film ansehen – " + de)}" data-en-aria-label="{esc("Watch the film – " + en_)}">'
                   f'{img("film", sid, "(min-width:900px) 420px, 70vw", de, en_)}</button>' for sid, de, en_ in STRIP)


# ------------------------------------------------------------------ Herkunft (Luftlinie nach Bardowick)
BARDOWICK = (53.293, 10.388)


def km(lat, lon):
    la1, lo1, la2, lo2 = map(math.radians, (BARDOWICK[0], BARDOWICK[1], lat, lon))
    a = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


ORIGINS = [("Flensburg", "Flensburg", km(54.78, 9.44)), ("Dresden", "Dresden", km(51.05, 13.74)), ("Aachen", "Aachen", km(50.78, 6.08)),
           ("Garmisch", "Garmisch", km(47.49, 11.10)), ("London", "London", km(51.51, -0.13)), ("Manchester", "Manchester", km(53.48, -2.24)),
           ("Südafrika", "South Africa", 9000)]


def origins():
    lo, hi = math.log(120), math.log(9000)
    rows = []
    for i, (de, en_, d) in enumerate(ORIGINS):
        v = (math.log(d) - lo) / (hi - lo)
        r = int(round(d / 10.0)) * 10
        label = f"{r:,}".replace(",", ".") + " km"
        label_en = f"{r:,} km"
        if d >= 9000:
            label, label_en = "rund 9.000 km", "about 9,000 km"
        rows.append(f'<li style="--v:{max(v, .05):.3f};--i:{i}"><b{en(en_)}>{de}</b><span class="origins__bar"><i></i></span><span class="num"{en(label_en)}>{label}</span></li>')
    return "".join(rows)


# ------------------------------------------------------------------ News
MON_DE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
MON_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def dstr(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d}. {MON_DE[m - 1]} {y}", f"{d} {MON_EN[m - 1]} {y}"


def posts():
    out = []
    for i, p in enumerate(NEWS["posts"]):
        dde, den = dstr(p["date"])
        lead = i == 0
        body_cls = "post__body" + ("" if lead else " is-clamped")
        more = "" if lead else f'<button class="post__more" type="button" aria-expanded="false"{en("Read more")}>Weiterlesen</button>'
        extra = f'<span class="stat"{en(p["extra_en"])}>{esc(p["extra_de"])}</span>' if p.get("extra_de") else ""
        com = f'<span class="stat">{I["chat"]}<span class="num">{p["comments"]}</span></span>' if p.get("comments") else ""
        out.append(
            f'<article class="post{" post--lead" if lead else ""} reveal" style="--d:{i % 3}">'
            f'<header class="post__head"><span class="post__ava"><img src="assets/img/brand/kerstin-420.webp" width="88" height="88" alt="" loading="lazy" decoding="async"></span>'
            f'<span class="post__who"><b>Kerstin Schütte</b><span><span{en("Host")}>Gastgeberin</span> · <time datetime="{p["date"]}"{en(den)}>{dde}</time></span></span>'
            f'<span class="post__fb">{I["fb"]}</span></header>'
            f'<p class="{body_cls}"{en(p["en"])}>{esc(p["de"])}</p>{more}'
            f'<footer class="post__foot"><span class="stat">{I["heart"]}<span class="num">{p["reactions"]}</span></span>{com}{extra}'
            f'<a href="{esc(p["url"])}" target="_blank" rel="noopener"{en("View on Facebook")}>Auf Facebook ansehen</a></footer></article>')
    return "\n".join(out)


# ------------------------------------------------------------------ Karte
def route_svg():
    hh, bw, lg, rs = (46, 58), (214, 150), (246, 198), (372, 212)
    main = [rs, (308, 222), lg, bw]
    length = sum(math.dist(main[i], main[i + 1]) for i in range(len(main) - 1))
    d_main = "M" + " L".join(f"{x},{y}" for x, y in main)
    return (f'<svg viewBox="0 0 420 290" role="img" aria-label="Lageskizze: Hamburg, Bardowick, Lüneburg und Reinstorf" data-en-aria-label="Sketch map: Hamburg, Bardowick, Lüneburg and Reinstorf" style="--len:{length:.0f}">'
            f'<path class="rt-line" d="M{hh[0]},{hh[1]} C110,70 168,104 {bw[0]},{bw[1]}"/>'
            f'<path class="rt-main" d="{d_main}"/>'
            f'<circle class="pt" cx="{hh[0]}" cy="{hh[1]}" r="7"/><circle class="pt" cx="{lg[0]}" cy="{lg[1]}" r="6"/><circle class="pt" cx="{rs[0]}" cy="{rs[1]}" r="6"/>'
            f'<circle class="star" cx="{bw[0]}" cy="{bw[1]}" r="11"/><circle cx="{bw[0]}" cy="{bw[1]}" r="20" fill="none" stroke="#FD0D91" stroke-width="2" opacity=".5"/>'
            f'<text x="38" y="34">Hamburg</text><text class="sm" x="128" y="34"{en("about 45 km")}>rund 45 km</text>'
            f'<text class="hot" x="190" y="142" text-anchor="end">Bardowick</text><text class="sm" x="190" y="162" text-anchor="end">Event-Fabrik</text>'
            f'<text x="262" y="186">Lüneburg</text><text class="sm" x="350" y="186"{en("6 km")}>6 km</text>'
            f'<text x="410" y="248" text-anchor="end">Reinstorf</text><text class="sm" x="410" y="268" text-anchor="end"{en("Heide Hotel · about 20 km")}>Heide Hotel · rund 20 km</text>'
            f'</svg>')


# ------------------------------------------------------------------ Seite
def card(icon, title, title_en, body, body_en, link=""):
    return (f'<article class="card reveal"><span class="card__ico">{I[icon]}</span>{T("h3", title, title_en)}{T("p", body, body_en)}{link}</article>')


MAPS = "https://www.google.com/maps/search/?api=1&query=Event-Fabrik+Bardowick%2C+Viti-Furth+2%2C+21357+Bardowick"
QUOTES = [
    ("q--big", "Was für eine Nacht voller Glück, Musik und wunderbaren Menschen. D-Train hautnah erleben – einfach unglaublich.", "What a night, full of happiness, music and wonderful people. Seeing D-Train up close — simply incredible.", "Petra", "Petra"),
    ("", "Thank you Germany. You did not disappoint. We made great memories.", "Thank you Germany. You did not disappoint. We made great memories.", "Cheryl", "Cheryl"),
    ("q--pink", "Soul is about togetherness, it’s about love. Soul meets Heide is the place to be.", "Soul is about togetherness, it’s about love. Soul meets Heide is the place to be.", "The British Collective · im Aftermovie", "The British Collective · in the aftermovie"),
    ("", "Dieser Abend hat sich in unsere Köpfe gepflanzt. Wir werden uns sicher noch daran erinnern, wenn wir das 10. Jubiläum gemeinsam feiern.", "This evening has planted itself in our heads. We’ll surely still remember it when we celebrate the 10th anniversary together.", "Guido", "Guido"),
    ("q--peach", "Menschen unterschiedlichen Alters, unterschiedlicher Nationalitäten kommen genau hier zusammen und feiern das Leben.", "People of different ages and different nationalities come together right here and celebrate life.", "Stimme aus dem Aftermovie", "A voice from the aftermovie"),
    ("", "Eine tolle Party, mit tollen Leuten, noch tolleren DJs und einer noch viel tolleren Gastgeberin.", "A great party with great people, even greater DJs and an even greater host.", "Nicole", "Nicole"),
    ("", "Most people who like soul music should come here. Every year, once a year — and just enjoy it.", "Most people who like soul music should come here. Every year, once a year — and just enjoy it.", "The British Collective · im Aftermovie", "The British Collective · in the aftermovie"),
]


def quotes():
    return "".join(f'<blockquote class="q {c} reveal" style="--d:{i % 3}">{T("p", de, en_)}<footer{en(wen)}>{w}</footer></blockquote>' for i, (c, de, en_, w, wen) in enumerate(QUOTES))


def page():
    k = IMG["kerstin"]
    cfg = {"event": EVENT["event"], "preview": {x: y for x, y in EVENT["preview"].items() if not x.startswith("_")}}
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Soul meets Heide", "url": "https://soulmeetsheide.com/",
          "description": "Lüneburgs Soul Night – Soul, Funk & Disco am Rand der Lüneburger Heide.", "email": MAIL, "sameAs": [FB, IG],
          "founder": {"@type": "Person", "name": "Kerstin Schütte"}}
    nav = [("#film", "Film", "Film"), ("#nacht", "Die Nacht", "The night"), ("#stimmen", "Stimmen", "Voices"), ("#chronik", "Chronik", "Story"), ("#anreise", "Anreise", "Getting there"), ("#news", "News", "News")]
    nav_html = "".join(f'<a href="{h}"{en(e)}>{d}</a>' for h, d, e in nav)
    menu_html = "".join(f'<a href="{h}"><small>{i + 1:02d}</small><span{en(e)}>{d}</span></a>' for i, (h, d, e) in enumerate(nav + [("#tickets", "Tickets", "Tickets")]))
    parts = []
    A = parts.append
    A(f'''<!doctype html>
<html lang="de" class="no-js" data-state="{EV["state"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title data-en="Soul meets Heide – Lüneburg’s Soul Night">Soul meets Heide – Lüneburgs Soul Night</title>
<meta name="description" content="Soul, Funk &amp; Disco am Rand der Lüneburger Heide. Einmal im Jahr. Live-Acts wie D-Train und The British Collective, DJs der Soul-Szene – und eine Nacht, die bleibt." data-en-content="Soul, funk &amp; disco on the edge of the Lüneburg Heath. Once a year. Live acts like D-Train and The British Collective, DJs from the soul scene — and a night that stays with you.">
<meta name="theme-color" content="#1A032C">
<meta property="og:type" content="website">
<meta property="og:title" content="Soul meets Heide – Lüneburgs Soul Night">
<meta property="og:description" content="Soul, Funk &amp; Disco am Rand der Heide. Einmal im Jahr.">
<meta property="og:image" content="{SITE["url"]}assets/img/brand/og.jpg">
<meta property="og:url" content="{SITE["url"]}">{ROBOTS}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/brand/icon-small.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/brand/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="assets/img/brand/apple-touch-icon-180.png">
<link rel="preload" href="assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" as="image" href="assets/img/film/hero-poster-1280.webp" imagesrcset="assets/img/film/hero-poster-640.webp 640w, assets/img/film/hero-poster-1280.webp 1280w" imagesizes="100vw" type="image/webp">
<link rel="stylesheet" href="assets/css/main.css?v={VERSION}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{SPRITE}
<a class="skip" href="#inhalt"{en("Skip to content")}>Zum Inhalt springen</a>
<canvas class="flecks" aria-hidden="true"></canvas>

<header class="head" data-on="night">
  <a class="head__logo" href="#top" aria-label="Soul meets Heide – Startseite" data-en-aria-label="Soul meets Heide – home">{icon_use("ico")}{word_use("word")}</a>
  <nav class="head__nav" aria-label="Hauptnavigation" data-en-aria-label="Main navigation">{nav_html}</nav>
  <div class="lang" role="group" aria-label="Sprache / Language"><button type="button" data-lang="de" aria-pressed="true" aria-label="Deutsch"><span>DE</span></button><button type="button" data-lang="en" aria-pressed="false" aria-label="English"><span>EN</span></button></div>
  <a class="head__cta btn" href="#tickets" data-show="tba">{I["bell"]}<span{en("Date alert")}>Termin-Alarm</span></a>
  <a class="head__cta btn" href="#tickets" data-show="onsale soldout">{I["ticket"]}<span>Tickets</span></a>
  <button class="head__menu" type="button" aria-label="Menü öffnen" data-en-aria-label="Open menu" aria-haspopup="dialog"><span></span></button>
</header>

<dialog class="menu" id="menu" aria-label="Menü" data-en-aria-label="Menu">
  <div class="menu__top"><a class="head__logo" href="#top">{icon_use("ico")}{word_use("word")}</a><button class="menu__close" type="button" data-close aria-label="Menü schließen" data-en-aria-label="Close menu">✕</button></div>
  <nav class="menu__list">{menu_html}</nav>
  <div class="menu__foot"><a class="btn btn--sm" href="#tickets" data-show="tba">{I["bell"]}<span{en("Date alert")}>Termin-Alarm</span></a><a class="btn btn--sm" href="#tickets" data-show="onsale soldout">{I["ticket"]}<span>Tickets</span></a><a class="btn btn--ghost btn--sm" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Facebook group")}>Facebook-Gruppe</span></a></div>
</dialog>

<main id="inhalt">
<!-- ============ HERO: Dämmerung über der Heide ============ -->
<section class="hero" id="top" data-theme="night" aria-label="Soul meets Heide">
  <div class="hero__stage">
    <div class="hero__sky"></div>
    <div class="hero__stars" aria-hidden="true">{stars()}</div>
    <div class="hero__glow"></div>
    {rays_svg()}
    <div class="hero__portal">
      <video muted loop playsinline autoplay preload="metadata" poster="assets/img/film/hero-poster-1280.webp" aria-hidden="true" tabindex="-1">
        <source src="assets/video/hero-loop-480.mp4" type="video/mp4" media="(max-width: 720px)">
        <source src="assets/video/hero-loop.mp4" type="video/mp4">
      </video>
    </div>
    <div class="hero__record">{record_svg()}</div>
    <div class="hero__hills">{HILLS}<div class="ground"></div></div>

    <div class="hero__content">
      <h1 class="hero__title"><span class="sr-only">Soul meets Heide</span>{hero_word()}</h1>
      <p class="hero__sub"{en("<b>Lüneburg’s Soul Night.</b> Soul, funk &amp; disco on the edge of the heath — once a year.")}><b>Lüneburgs Soul Night.</b> Soul, Funk &amp; Disco am Rand der Heide – einmal im Jahr.</p>
      <p class="hero__status" data-show="tba"><span class="dot"></span><span{en("Vol. III · date to be announced")}>Vol. III · Termin folgt</span></p>
      <p class="hero__status" data-show="onsale"><span class="dot"></span><span><span data-bind="edition"></span> · <span data-bind="date-short"></span> · <span data-bind="venue"></span></span></p>
      <div class="hero__ctas">
        <a class="btn" href="#tickets" data-show="onsale">{I["ticket"]}<span{en("Get tickets")}>Tickets sichern</span></a>
        <button class="btn" type="button" data-film data-show="tba">{I["play"]}<span{en('Watch the film<span class="opt"> · 1:54</span>')}>Film ansehen<span class="opt"> · 1:54</span></span></button>
        <button class="btn btn--ghost" type="button" data-film data-show="onsale">{I["play"]}<span{en("Watch the film")}>Film ansehen</span></button>
        <a class="btn btn--ghost" href="#tickets" data-show="tba">{I["bell"]}<span{en("Date alert")}>Termin-Alarm</span></a>
      </div>
    </div>

    <div class="film" aria-hidden="true" inert>
      <div class="film__inner">
        <p class="eyebrow"{en("Aftermovie · Vol. II · 17 October 2026")}>Aftermovie · Vol. II · 17. Oktober 2026</p>
        <h2 class="display film__title"{en("The film.")}>Der Film.</h2>
        <button class="film__play" type="button" data-film aria-label="Film abspielen, 1 Minute 54, mit Ton" data-en-aria-label="Play the film, 1 minute 54, with sound">{I["play"]}</button>
        <p class="film__meta"{en("1:54 · sound on")}>1:54 · mit Ton</p>
      </div>
      <blockquote class="film__quote">“Soul is about togetherness, it’s about love.”<cite>The British Collective</cite></blockquote>
    </div>
  </div>
  <span class="anchor-film" id="film"></span>
</section>

<!-- ============ MANIFEST ============ -->
<section class="manifest" data-theme="night" aria-labelledby="h-manifest">
  <div class="wrap manifest__grid">
    <div>
      <p class="eyebrow reveal" id="h-manifest"{en("What to expect")}>Was dich erwartet</p>
      <p class="manifest__text" data-words style="margin-top:22px"{en("Soul, funk, disco, rare grooves, neo soul and nu disco. <strong>That’s what’s on the bill.</strong> What happens next can’t be printed on a bill: the moment the energy builds between the stage and the crowd. When the spark jumps. You can’t plan it. Can’t copy it. Can’t stream it. <strong>You have to be there.</strong>")}>Soul, Funk, Disco, Rare Grooves, Neo Soul und Nu Disco. <strong>Das steht im Programm.</strong> Was dann passiert, lässt sich nicht ins Programm schreiben: der Moment, in dem sich die Energie zwischen Bühne und Publikum auflädt. Wenn der Funke überspringt. Das lässt sich nicht planen. Nicht kopieren. Nicht streamen. <strong>Man muss dabei sein.</strong></p>
    </div>
    <figure class="reveal">
      <blockquote class="display manifest__punch"><span{en("It doesn’t get more soul than this.")}>Mehr Soul geht nicht.</span><span class="b"{en("And all of it on the heath.")}>Und das in der Heide.</span></blockquote>
      <figcaption class="manifest__cite"{en("— a voice from the 2026 aftermovie")}>— eine Stimme aus dem Aftermovie 2026</figcaption>
    </figure>
    <ul class="facts reveal">
      <li><b>2</b><span{en("nights since 2025. The premiere sold out completely.")}>Nächte seit 2025. Die Premiere war restlos ausverkauft.</span></li>
      <li><b>3</b><span{en("countries our guests travelled from: Germany, the UK and South Africa.")}>Länder, aus denen Gäste anreisten: Deutschland, Großbritannien und Südafrika.</span></li>
      <li><b>1×</b><span{en("a year. “Every year, once a year — and just enjoy it.”")}>im Jahr. „Every year, once a year – and just enjoy it.“</span></li>
    </ul>
  </div>
</section>

<!-- ============ FILMSTREIFEN Vol. II ============ -->
<section class="strip" data-theme="night" aria-labelledby="h-strip">
  <div class="wrap strip__head">
    <p class="eyebrow" id="h-strip"{en("Vol. II · 17 October 2026 · stills from the film")}>Vol. II · 17. Oktober 2026 · Bilder aus dem Film</p>
    <button class="link-arrow" type="button" data-film><span{en("Watch the film · 1:54")}>Film ansehen · 1:54</span>{ico("arrow")}</button>
  </div>
  <div class="strip__view"><div class="strip__track">{strip()}</div></div>
</section>

<!-- ============ DIE NACHT ============ -->
<section class="night" id="nacht" data-theme="night" aria-labelledby="h-nacht">
  <div class="night__amb" aria-hidden="true"></div>
  <div class="wrap">
    <header class="night__head">
      <p class="eyebrow reveal"{en("The premiere · 3 October 2025")}>Die Premiere · 3. Oktober 2025</p>
      <h2 class="display h2 reveal" id="h-nacht"{en("One night, <em>minute by minute.</em>")}>Eine Nacht, <em>Minute für Minute.</em></h2>
      <p class="lede reveal"{en("Scroll through the evening. The clock runs with you — every time shown is the moment the photo was taken.")}>Scroll durch den Abend. Die Uhr läuft mit – jede Zeit ist der Moment, in dem das Foto entstand.</p>
      <p class="reveal"><button class="link-arrow" type="button" data-lb="1816">{ico("grid")}<span{en("Or jump straight to all 32 photos")}>Oder gleich alle 32 Bilder ansehen</span></button></p>
    </header>
    <div class="night__layout">
      <aside class="hud" aria-hidden="true">
        <div class="hud__clock"><span class="hud__h">18</span><span class="colon">:</span><span class="hud__m">16</span></div>
        <p class="hud__date"><span class="d1"{en("Fri 3 Oct 2025")}>Fr., 3. Okt. 2025</span><span class="d2"{en("Sat 4 Oct 2025")}>Sa., 4. Okt. 2025</span></p>
        <p class="hud__chapter">{CH[1][0]}</p>
        <div class="hud__scale">{"".join(f'<span style="top:{i / 7 * 100:.2f}%">{(18 + i) % 24:02d}:00</span>' for i in range(8))}<i class="hud__needle"></i></div>
      </aside>
      <div class="rows">
{timeline()}
        <div class="night__more reveal">
          <div><p{en("These were 22 of 32 photos from the premiere. The rest are just as good.")}>Das waren 22 von 32 Bildern der Premiere. Der Rest ist genauso gut.</p><p class="credit" style="margin-top:8px"><span{en("Photos:")}>Fotos:</span> Thomas Laukat · <a href="https://www.lauk.at" target="_blank" rel="noopener">lauk.at</a></p></div>
          <button class="btn btn--ghost" type="button" data-lb="1816">{I["arrow"]}<span{en("See all 32 photos")}>Alle 32 Bilder ansehen</span></button>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ============ MORGEN ============ -->
<div class="dawn" data-theme="night" aria-hidden="true">
  <span class="theme-mark" data-theme="paper" style="height:36%"></span>
  <div class="dawn__sun"></div>
  <div class="dawn__hill"><svg viewBox="0 0 1600 220"><path fill="#F8EDE0" d="M-40,120C220,60 420,96 660,124C900,152 1160,70 1640,104V230H-40Z"/></svg></div>
  <p{en("And then it gets light.")}>Und dann wird es hell.</p>
</div>

<!-- ============ STIMMEN ============ -->
<section class="sec voices" id="stimmen" data-theme="paper" aria-labelledby="h-stimmen">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow reveal"{en("The morning after")}>Der Morgen danach</p>
      <h2 class="display h2 reveal" id="h-stimmen"{en("“It wasn’t just an event. <em>It was a feeling.</em>”")}>„Das war nicht einfach ein Event. <em>Das war ein Gefühl.</em>“</h2>
      <p class="lede reveal"{en("What stays when the music stops.")}>Was bleibt, wenn die Musik aus ist.</p>
    </header>
    <div class="quotes">{quotes()}</div>
    <div class="origins">
      <div>
        <h3 class="display reveal" style="font-size:clamp(1.9rem,3.6vw,3.2rem)"{en("How far people travel for a <em>good night.</em>")}>So weit fährt man für eine <em>gute Nacht.</em></h3>
        <p class="lede reveal" style="margin-top:16px"{en("From Flensburg to Garmisch, from Dresden to Aachen — and from London, Manchester and even South Africa. People who go a long way to share exactly this evening.")}>Von Flensburg bis Garmisch, von Dresden bis Aachen – und aus London, Manchester und sogar Südafrika. Menschen, die weite Wege auf sich nehmen, um genau diesen Abend gemeinsam zu erleben.</p>
      </div>
      <div>
        <ul class="origins__list">{origins()}</ul>
        <p class="origins__note"{en("As the crow flies to Bardowick, rounded.")}>Luftlinie bis Bardowick, gerundet.</p>
      </div>
    </div>
  </div>
</section>

<!-- ============ GASTGEBERIN ============ -->
<section class="sec host" id="gastgeberin" data-theme="paper" aria-labelledby="h-host">
  <div class="wrap">
    <div class="host__grid">
      <div class="host__pic reveal">
        <div class="frame"><img src="assets/img/brand/kerstin-720.webp" srcset="assets/img/brand/kerstin-420.webp 420w, assets/img/brand/kerstin-720.webp 720w, assets/img/brand/kerstin-960.webp 960w" sizes="(min-width:860px) 38vw, 88vw" width="{k["w"]}" height="{k["h"]}" alt="Kerstin Schütte lacht herzlich in die Kamera" data-en-alt="Kerstin Schütte laughing warmly at the camera" loading="lazy" decoding="async"></div>
        <span class="tag"{en("Labour of love")}>Herzensprojekt</span>
      </div>
      <div class="host__text">
        <p class="eyebrow reveal"{en("Your host")}>Die Gastgeberin</p>
        <h2 class="display h2 reveal" id="h-host" style="font-size:clamp(2.1rem,4.4vw,4rem)"{en("The person behind Soul meets Heide <em>is me — Kerstin.</em>")}>Hinter Soul meets Heide <em>stehe ich – Kerstin.</em></h2>
        <p class="reveal"{en("With a great passion for live music, the wish to bring people together — and to build a stage for exactly that.")}>Mit einer großen Leidenschaft für Live-Musik, dem Wunsch, Menschen zu verbinden – und eine Bühne dafür zu schaffen.</p>
        <p class="reveal"{en("It was never about putting on an event. It was about creating the evening I had been missing myself.")}>Es ging nie darum, ein Event zu machen. Sondern einen Abend zu schaffen, den man selbst vermisst hat.</p>
        <blockquote class="host__quote reveal"{en("“Soul meets Heide is my passion project — it came from deep in my heart.”")}>„Soul meets Heide ist mein Herzensprojekt – entstanden aus ganz tiefem Herzen.“</blockquote>
        <p class="host__sign reveal"{en("Kerstin Schütte · host")}>Kerstin Schütte · Gastgeberin</p>
      </div>
    </div>
    <div class="team reveal">
      <div><h4{en("The team")}>Das Team</h4><p{en("Evenings like this are never made alone. It takes people with a feel for detail, for atmosphere, for timing.")}>Solche Abende entstehen nicht allein. Es braucht Menschen mit Gespür für Details, für Atmosphäre, für Timing.</p></div>
      <div><h4{en("Sound · Tech · Visuals")}>Sound · Technik · Visuals</h4><p>MSCCD Eventmanagement</p></div>
      <div><h4{en("Photos")}>Fotos</h4><p>Thomas Laukat</p></div>
    </div>
  </div>
</section>

<!-- ============ CHRONIK ============ -->
<section class="sec" id="chronik" data-theme="paper" aria-labelledby="h-chronik">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow reveal"{en("The story so far")}>Chronik</p>
      <h2 class="display h2 reveal" id="h-chronik"{en("Released <em>so far.</em>")}>Bisher <em>erschienen.</em></h2>
      <p class="lede reveal"{en("Two nights are behind us. The third is in the making.")}>Zwei Nächte liegen hinter uns. Die dritte ist in Arbeit.</p>
    </header>
    <div class="sleeves">
      <article class="sleeve reveal" style="--d:0">
        <div class="sleeve__art"><div class="sleeve__disc" style="--lab:#2B3FE0"></div>
          <div class="sleeve__cover" style="--pos:30% 50%">{img("photos", "2309", "(min-width:900px) 30vw, 90vw", "D-Train mit Mikrofon vor blauem Vorhang", "D-Train with a microphone in front of a blue curtain")}
            <p class="sleeve__cat"><span>SMH-001</span><span>2025</span></p>
            <p class="sleeve__title"><small{en("Vol. I · The premiere")}>Vol. I · Die Premiere</small>D-Train</p>
          </div><span class="sticker"{en("Sold out")}>Ausverkauft</span></div>
        <div class="sleeve__info"><h3{en("3 October 2025")}>3. Oktober 2025</h3>
          <dl><dt>Live</dt><dd>D-Train</dd><dt>DJs</dt><dd{en("Hand-picked DJs from the German soul scene")}>Ausgewählte DJs der deutschen Soul-Szene</dd><dt{en("Guests")}>Gäste</dt><dd{en("From Flensburg to South Africa")}>Von Flensburg bis Südafrika</dd></dl>
          <a class="link-arrow" href="#nacht"><span{en("The night in pictures")}>Die Nacht in Bildern</span>{ico("arrow")}</a></div>
      </article>
      <article class="sleeve reveal" style="--d:1">
        <div class="sleeve__art"><div class="sleeve__disc" style="--lab:#FD0D91"></div>
          <div class="sleeve__cover">{img("film", "trio", "(min-width:900px) 30vw, 90vw", "The British Collective zu dritt auf der Bühne", "The British Collective, three singers on stage")}
            <p class="sleeve__cat"><span>SMH-002</span><span>2026</span></p>
            <p class="sleeve__title"><small>Vol. II · Back to Disco</small>The British Collective</p>
          </div></div>
        <div class="sleeve__info"><h3{en("17 October 2026")}>17. Oktober 2026</h3>
          <dl><dt>Live</dt><dd>The British Collective feat. Omar · Junior · Don-E</dd><dt>DJs</dt><dd>Akim B (Absolut Soul, DE) · Jon Jules (Mi-Soul Radio, UK) · Captain Funk (Nord, FR)</dd><dt{en("Venue")}>Ort</dt><dd{en("Event-Fabrik, Bardowick near Lüneburg")}>Event-Fabrik, Bardowick bei Lüneburg</dd></dl>
          <button class="link-arrow" type="button" data-film><span{en("Watch the film")}>Den Film ansehen</span>{ico("arrow")}</button></div>
      </article>
      <article class="sleeve sleeve--white reveal" style="--d:2">
        <div class="sleeve__art"><div class="sleeve__disc" style="--lab:#FDD174"></div>
          <div class="sleeve__cover"><span class="sleeve__hole"></span>
            <p class="sleeve__cat"><span>SMH-003</span><span data-show="tba"{en("in the making")}>in Arbeit</span><span data-show="onsale soldout" data-bind="date-short"></span></p>
            <p class="sleeve__title" data-show="tba"><small>Vol. III</small><span{en("To be continued.")}>Fortsetzung folgt.</span></p>
            <p class="sleeve__title" data-show="onsale soldout"><small data-bind="edition"></small><span data-bind="motto"></span></p>
          </div></div>
        <div class="sleeve__info" data-show="tba"><h3{en("Date to be announced")}>Termin folgt</h3>
          <p style="color:var(--ink-soft)"{en("“Here’s to next time: Soul meets Heide 3!” — Kerstin, in the aftermovie.")}>„Fürs nächste Mal: Soul meets Heide 3 – auf!“ – Kerstin im Aftermovie.</p>
          <a class="link-arrow" href="#tickets"><span{en("Set a date alert")}>Termin-Alarm einrichten</span>{ico("arrow")}</a></div>
        <div class="sleeve__info" data-show="onsale soldout"><h3 data-bind="date-long"></h3>
          <dl><dt>Live</dt><dd data-bind="live"></dd><dt>DJs</dt><dd data-bind="djs"></dd><dt{en("Venue")}>Ort</dt><dd data-bind="venue"></dd></dl>
          <a class="link-arrow" href="#tickets"><span{en("Get tickets")}>Tickets sichern</span>{ico("arrow")}</a></div>
      </article>
    </div>
  </div>
</section>

<!-- ============ GUT ZU WISSEN ============ -->
<section class="sec info" id="anreise" data-theme="paper" aria-labelledby="h-info">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow reveal"{en("Good to know")}>Gut zu wissen</p>
      <h2 class="display h2 reveal" id="h-info"{en("Getting there, settling in, <em>sleeping in.</em>")}>Anreisen, ankommen, <em>ausschlafen.</em></h2>
      <p class="lede reveal"{en("This is how it worked at Vol. II. Venue, times and details for Vol. III will be announced together with the date.")}>So lief es bei Vol. II. Ort, Zeiten und Details für Vol. III geben wir zusammen mit dem Termin bekannt.</p>
    </header>
    <div class="info__grid">
      {card("pin", "Event-Fabrik Bardowick", "Event-Fabrik Bardowick", "Viti-Furth 2, 21357 Bardowick – direkt vor den Toren Lüneburgs. Hier haben wir 2026 gefeiert.", "Viti-Furth 2, 21357 Bardowick — right on Lüneburg’s doorstep. This is where we celebrated in 2026.", f'<a class="link-arrow" href="{MAPS}" target="_blank" rel="noopener"><span{en("Open in Maps")}>In Karten öffnen</span>{ico("ext", 16)}</a>')}
      {card("bed", "Heide Hotel Reinstorf", "Heide Hotel Reinstorf", "Alte Schulstraße 6, 21400 Reinstorf. Bisher unser Zuhause fürs Wochenende – bei der Reservierung das Stichwort <b>„Soul meets Heide“</b> nennen.", "Alte Schulstraße 6, 21400 Reinstorf. Our home for the weekend so far — mention the keyword <b>“Soul meets Heide”</b> when you book.")}
      {card("bus", "Bus-Shuttle", "Shuttle bus", "2026 fuhr der Bus um <b>20:00 Uhr</b> am Hotel ab und um <b>02:00 Uhr</b> wieder zurück – für <b>10 €</b> pro Person, hin und zurück.", "In 2026 the bus left the hotel at <b>8 pm</b> and headed back at <b>2 am</b> — <b>€10</b> per person for the return trip.")}
      {card("tix", "Nur im Vorverkauf", "Advance tickets only", "Tickets gibt es über Eventim Light. Die Premiere war ausverkauft, eine Abendkasse gab es nicht – wer dabei sein will, ist besser früh dran.", "Tickets are sold through Eventim Light. The premiere sold out and there was no box office on the night — so it pays to be early.")}
      {card("disc", "Was läuft", "What’s playing", "Soul, Funk, Disco, Rare Grooves, Neo Soul und Nu Disco – live auf der Bühne und von DJs, die ihre Platten lieben.", "Soul, funk, disco, rare grooves, neo soul and nu disco — live on stage and from DJs who love their records.")}
      {card("mail", "Noch Fragen?", "Any questions?", "Zu Tickets, Anreise oder dem Abend: Schreib uns einfach. Wir antworten persönlich.", "About tickets, travel or the night itself: just write to us. We answer personally.", f'<a class="link-arrow" href="mailto:{MAIL}">{MAIL}</a>')}
    </div>
    <div class="route reveal">
      <div><h3{en("Between Hamburg and the heath.")}>Zwischen Hamburg und der Heide.</h3>
        <p{en("Bardowick lies about 45 km south-east of Hamburg and six kilometres from Lüneburg. From the Heide Hotel Reinstorf it is roughly 20 km — exactly the route the shuttle takes.")}>Bardowick liegt rund 45 km südöstlich von Hamburg und sechs Kilometer vor Lüneburg. Vom Heide Hotel Reinstorf sind es etwa 20 km – genau die Strecke, die der Shuttle fährt.</p></div>
      {route_svg()}
    </div>
  </div>
</section>

<!-- ============ NEWS ============ -->
<section class="sec" id="news" data-theme="paper" aria-labelledby="h-news">
  <div class="wrap">
    <div class="news__top">
      <header class="sec__head">
        <p class="eyebrow reveal"{en("News from the group")}>Neues aus der Gruppe</p>
        <h2 class="display h2 reveal" id="h-news"{en("Where the soul family <em>meets.</em>")}>Wo die Soul-Familie <em>sich trifft.</em></h2>
        <p class="lede reveal"{en(str(NEWS["members"]) + " members, music every day — and every announcement first. Here are Kerstin’s latest posts from our Facebook group.")}>{NEWS["members"]} Mitglieder, täglich Musik – und alle Ankündigungen zuerst. Hier die jüngsten Beiträge von Kerstin aus unserer Facebook-Gruppe.</p>
      </header>
      <div class="news__cta reveal"><a class="btn btn--ink" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Join the group")}>Zur Gruppe</span></a><a class="btn btn--line" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a></div>
    </div>
    <div class="feed">
{posts()}
    </div>
    <p class="news__note"{en("Posts by the host, taken from the public Facebook group (as of " + dstr(NEWS["stand"])[1] + "). Reading them here sends no data to Facebook.")}>Beiträge der Gastgeberin, übernommen aus der öffentlichen Facebook-Gruppe (Stand: {dstr(NEWS["stand"])[0]}). Beim Lesen hier werden keine Daten an Facebook übertragen.</p>
  </div>
</section>

<!-- ============ TICKETS ============ -->
<section class="tix" id="tickets" aria-labelledby="h-tix">
  <div class="tix__sky" data-theme="paper"><div class="wrap">
    <div class="tix__grid">
      <div class="tix__text">
        <p class="eyebrow reveal">Tickets · <span data-bind="edition">Vol. III</span></p>
        <h2 class="display h2 reveal" id="h-tix" data-show="tba"{en("Vol. III <em>is coming.</em>")}>Vol. III <em>kommt.</em></h2>
        <h2 class="display h2 reveal" data-show="onsale"{en("Be <em>there.</em>")}>Sei <em>dabei.</em></h2>
        <p class="lede reveal" data-show="tba"{en("“Here’s to next time: Soul meets Heide 3!” says Kerstin in the film. You’ll hear the date and line-up first in the group — and this is exactly where ticket sales will open.")}>„Fürs nächste Mal: Soul meets Heide 3 – auf!“, sagt Kerstin im Film. Termin und Line-up erfährst du zuerst in der Gruppe – und genau hier startet dann der Vorverkauf.</p>
        <p class="lede reveal" data-show="onsale"><b data-bind="date-long"></b> · <span data-bind="venue"></span>. <span{en("Tickets are sold through Eventim Light — right here, no detours.")}>Der Vorverkauf läuft über Eventim Light – direkt hier, ohne Umweg.</span></p>
        <div class="tix__actions reveal" data-show="tba">
          <a class="btn btn--ink" href="{MAILTO_DE}" data-en-href="{MAILTO_EN}">{I["bell"]}<span{en("Date alert by email")}>Termin-Alarm per E-Mail</span></a>
          <a class="btn btn--line" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Join the group")}>Der Gruppe beitreten</span></a>
          <button class="btn btn--line" type="button" data-share>{I["share"]}<span{en("Send to friends")}>Freunden schicken</span></button>
        </div>
        <div class="tix__actions reveal" data-show="onsale">
          <a class="btn btn--ink" href="#shop" data-shop-load>{I["ticket"]}<span{en("Choose tickets")}>Tickets auswählen</span></a>
          <button class="btn btn--line" type="button" data-ics>{I["cal"]}<span{en("Add to calendar")}>In den Kalender</span></button>
          <button class="btn btn--line" type="button" data-share>{I["share"]}<span{en("Send to friends")}>Freunden schicken</span></button>
        </div>
        <p class="tix__fine reveal" data-show="tba"{en("The date alert opens your email app with a ready-made message to us. We’ll get in touch as soon as tickets go on sale. The premiere sold out — there was no box office on the night.")}>Der Termin-Alarm öffnet dein E-Mail-Programm mit einer fertigen Nachricht an uns. Wir melden uns, sobald der Vorverkauf startet. Die Premiere war ausverkauft – eine Abendkasse gab es nicht.</p>
        <p class="tix__fine reveal" data-show="onsale"><b data-bind="countdown"></b> <span{en("Advance tickets only — the premiere sold out and there was no box office on the night.")}>Nur im Vorverkauf – die Premiere war ausverkauft, eine Abendkasse gab es nicht.</span></p>
      </div>
      <div class="ticket reveal" aria-hidden="true">
        <div class="ticket__top">{img("film", "ball", "430px", "", "", extra=' class="bg"')}
          <p class="ticket__row"><span>Admit one</span><span>Nº 003</span></p>
          <p class="ticket__vol" data-show="tba">Vol. <em>III</em></p>
          <p class="ticket__vol" data-show="onsale soldout" data-bind="edition"></p>
          {word_use("ticket__logo")}
        </div>
        <div class="ticket__stub">
          <dl class="ticket__facts">
            <div><dt{en("Date")}>Datum</dt><dd data-bind="date-short"></dd></div>
            <div><dt{en("Venue")}>Ort</dt><dd data-bind="venue"></dd></div>
            <div><dt{en("Music")}>Musik</dt><dd>Soul · Funk · Disco</dd></div>
            <div><dt{en("Tickets")}>Tickets</dt><dd{en("Advance sale only")}>Nur Vorverkauf</dd></div>
          </dl>
          <div class="ticket__bar"></div>
        </div>
      </div>
    </div>
  </div></div>
  <div class="tix__dusk" data-theme="night"><div class="wrap">
    <div class="shop reveal" id="shop">
      <div class="shop__gate">
        <div>
          <h3 data-show="tba"{en("The ticket shop")}>Der Ticketshop</h3>
          <h3 data-show="onsale soldout"{en("Choose your tickets")}>Tickets auswählen</h3>
          <p data-show="tba"{en("Tickets are sold through Eventim Light. No date is listed there yet — the shop will fill up as soon as Vol. III is announced. You can load it now if you like. Loading it transfers data to Eventim Light.")}>Der Vorverkauf läuft über Eventim Light. Dort ist noch kein Termin gelistet – der Shop füllt sich, sobald Vol. III angekündigt ist. Wer mag, kann ihn trotzdem schon laden. Beim Laden werden Daten an Eventim Light übertragen.</p>
          <p data-show="onsale soldout"{en("Secure checkout via Eventim Light. Loading the shop transfers data to Eventim Light.")}>Sicher bezahlen über Eventim Light. Beim Laden des Shops werden Daten an Eventim Light übertragen.</p>
        </div>
        <button class="btn btn--ink" type="button" data-shop-load>{I["ticket"]}<span data-show="tba"{en("Load the shop")}>Shop laden</span><span data-show="onsale soldout"{en("Open ticket shop")}>Ticketshop öffnen</span></button>
      </div>
      <div class="shop__frame" aria-live="polite"></div>
    </div>
  </div></div>
</section>
</main>

<!-- ============ FUSS ============ -->
<footer class="foot" data-theme="night">
  <div class="wrap">
    <div class="foot__top">
      <img class="foot__logo" src="assets/img/brand/logo-primary.svg" width="1206" height="1058" alt="Soul meets Heide" loading="lazy" decoding="async">
      <div>
        <p class="display foot__say"{en("Until the next <em>dusk.</em>")}>Bis zur nächsten <em>Dämmerung.</em></p>
        <div class="foot__contact">
          <p style="color:var(--cream-soft)"{en("Questions about the night, tickets or getting there?")}>Fragen zum Abend, zu Tickets oder zur Anreise?</p>
          <a class="foot__mail" href="mailto:{MAIL}">{MAIL}</a>
          <div class="foot__social"><a class="btn btn--ghost btn--sm" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Facebook group")}>Facebook-Gruppe</span></a><a class="btn btn--ghost btn--sm" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a><button class="btn btn--ghost btn--sm" type="button" data-share>{I["share"]}<span{en("Share this page")}>Seite teilen</span></button></div>
        </div>
      </div>
    </div>
    <div class="foot__bottom">
      <p>© 2026 Kerstin Schütte · Soul meets Heide · <span{en("Photos: Thomas Laukat")}>Fotos: Thomas Laukat</span></p>
      <p{en("No cookies, no tracking. Fonts, photos and film are served by this site; Facebook and Eventim only load when you ask for them.")}>Keine Cookies, kein Tracking. Schriften, Fotos und Film liegen auf dieser Seite; Facebook und Eventim laden erst, wenn du es willst.</p>
      <nav aria-label="Rechtliches" data-en-aria-label="Legal"><a href="https://soulmeetsheide.com/impressum"{en("Legal notice")}>Impressum</a><a href="https://soulmeetsheide.com/datenschutz/"{en("Privacy")}>Datenschutz</a><a href="#top"{en("Back to top ↑")}>Nach oben ↑</a></nav>
    </div>
  </div>
</footer>

<!-- ============ Dialoge ============ -->
<dialog class="cine" id="cine" aria-label="Aftermovie Vol. II" data-en-aria-label="Aftermovie Vol. II">
  <div class="cine__bar"><span>Soul meets Heide · Aftermovie Vol. II · 2026</span><button class="x" type="button" data-close aria-label="Film schließen" data-en-aria-label="Close film">✕</button></div>
  <video controls playsinline preload="none" poster="assets/img/film/ball-1600.webp" data-sd="assets/video/film-720.mp4" data-hd="assets/video/film-1080.mp4"></video>
</dialog>
<dialog class="lb" id="lb" aria-label="Fotogalerie" data-en-aria-label="Photo gallery">
  <div class="cine__bar"><span class="lb__count num">1 / 32</span><button class="x" type="button" data-close aria-label="Galerie schließen" data-en-aria-label="Close gallery">✕</button></div>
  <div class="lb__stage"><img alt="" decoding="async"><button class="lb__nav lb__nav--p" type="button" aria-label="Vorheriges Bild" data-en-aria-label="Previous photo">‹</button><button class="lb__nav lb__nav--n" type="button" aria-label="Nächstes Bild" data-en-aria-label="Next photo">›</button></div>
  <div><p class="lb__cap"></p><div class="lb__strip"></div></div>
</dialog>
<div class="dock" aria-hidden="true"><a class="btn btn--sm" href="#tickets" data-show="tba" tabindex="-1">{I["bell"]}<span{en("Date alert")}>Termin-Alarm</span></a><a class="btn btn--sm" href="#tickets" data-show="onsale soldout" tabindex="-1">{I["ticket"]}<span>Tickets</span></a></div>
<p class="toast" role="status" aria-live="polite"></p>
<p class="preview-flag" hidden><span{en("Preview: this is how the page looks during ticket sales (sample data from Vol. II).")}>Vorschau: So sieht die Seite im Vorverkauf aus (Beispieldaten von Vol. II).</span><a href="./"{en("Back")}>Zurück</a></p>

<script type="application/json" id="smh-config">{json.dumps(cfg, ensure_ascii=False)}</script>
<script type="application/json" id="smh-gallery">{json.dumps(GALLERY, ensure_ascii=False)}</script>
<script src="assets/js/main.js?v={VERSION}" defer></script>
</body>
</html>
''')
    return "".join(parts)


if __name__ == "__main__":
    random.seed(3)
    out = page()
    open(OUT, "w", encoding="utf-8").write(out)
    print("geschrieben:", OUT, f"({len(out) / 1024:.0f} KB)")
