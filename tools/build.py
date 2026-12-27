#!/usr/bin/env python3
"""Baut die Website aus den Inhalten in src/ (event.json, news.json, images.json, logo_data.json).

Aufruf:  python3 tools/build.py
Erzeugt: site/index.html, site/impressum.html, site/datenschutz.html, site/feed.xml, site/soul-meets-heide.ics
Texte stehen zweisprachig in dieser Datei: jeweils (Deutsch, Englisch).
"""
import json, math, os, html, datetime, random, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
SITE_DIR = os.path.join(ROOT, "site")
load = lambda n: json.load(open(os.path.join(SRC, n), encoding="utf-8"))
IMG, LOGO, EVENT, NEWS = load("images.json"), load("logo_data.json"), load("event.json"), load("news.json")
VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")
NB = "\u2011"            # geschützter Bindestrich: „D‑Train“ und „Don‑E“ werden nie getrennt

esc = lambda s: html.escape(str(s), quote=True)
q = lambda s: urllib.parse.quote(s, safe="")


def en(text):
    """Attribut mit der englischen Fassung (wird per JS eingesetzt)."""
    return f' data-en="{esc(text)}"'


def T(tag, de, en_, cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f"<{tag}{c}{attrs}{en(en_)}>{de}</{tag}>"


# ------------------------------------------------------------------ Bilder
FOLDER = {"photos": ("photos", "p"), "film": ("film", ""), "vol2": ("vol2", "")}


def img(kind, pid, sizes, alt, alt_en, lazy=True, extra=""):
    m = IMG[kind][pid]
    folder, prefix = FOLDER[kind]
    base = f"assets/img/{folder}/{prefix}{pid}"
    srcset = ", ".join(f"{base}-{w}.webp {w}w" for w in m["sizes"])
    mid = [w for w in m["sizes"] if w <= 1100][0]
    load_ = ' loading="lazy" decoding="async"' if lazy else ' decoding="async" fetchpriority="high"'
    return (f'<img src="{base}-{mid}.webp" srcset="{srcset}" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" '
            f'alt="{esc(alt)}" data-en-alt="{esc(alt_en)}"{load_}{extra}>')


# ------------------------------------------------------------------ Icons
def _s(d, w=2):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/></svg>'


I = {
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5Z"/></svg>',
    "pause": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 4.5h3.2v15H7zM13.8 4.5H17v15h-3.2z"/></svg>',
    "arrow": _s("M5 12h14M13 6l6 6-6 6", 2.2),
    "down": _s("M12 5v14M6 13l6 6 6-6", 2.2),
    "ext": _s("M8 16 18 6M9 6h9v9", 2.2),
    "bell": _s("M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15L6 16Zm4 4.2a2.2 2.2 0 0 0 4 0"),
    "ticket": _s("M4 8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4V8Zm10-2v12"),
    "share": _s("M12 15V4m0 0L8 8m4-4 4 4M6 12v6.5A1.5 1.5 0 0 0 7.5 20h9a1.5 1.5 0 0 0 1.5-1.5V12"),
    "cal": _s("M5 6.5h14a1.5 1.5 0 0 1 1.5 1.5v10.5A1.5 1.5 0 0 1 19 20H5a1.5 1.5 0 0 1-1.5-1.5V8A1.5 1.5 0 0 1 5 6.5ZM8 4v4m8-4v4M3.5 11h17"),
    "grid": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/></svg>',
    "mailto": _s("M4 6.5h16v11H4zM4.5 7l7.5 6 7.5-6"),
    "phone": _s("M6.5 3.5h3l1.5 4-2 1.5a12 12 0 0 0 6 6l1.5-2 4 1.5v3a2 2 0 0 1-2 2A16.5 16.5 0 0 1 4.5 5.5a2 2 0 0 1 2-2Z"),
    "pin": '<svg viewBox="0 0 24 24"><path d="M12 21s-6.5-5.7-6.5-11A6.5 6.5 0 0 1 12 3.5 6.5 6.5 0 0 1 18.5 10c0 5.3-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.4"/></svg>',
    "bed": '<svg viewBox="0 0 24 24"><path d="M3 18v-6.5A2.5 2.5 0 0 1 5.5 9h13a2.5 2.5 0 0 1 2.5 2.5V18M3 15h18M6 9V6.5A1.5 1.5 0 0 1 7.5 5h9A1.5 1.5 0 0 1 18 6.5V9M3 18v1.5M21 18v1.5"/></svg>',
    "bus": '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="13" rx="3"/><path d="M4 11h16M8 17v2.5M16 17v2.5"/><circle cx="8" cy="14" r=".6"/><circle cx="16" cy="14" r=".6"/></svg>',
    "tix": '<svg viewBox="0 0 24 24"><path d="M4 8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-2a2 2 0 0 0 0-4V8Z"/><path d="M14 6v12" stroke-dasharray="2 2.5"/></svg>',
    "car": '<svg viewBox="0 0 24 24"><path d="M4 16v-3.5l2-5A2 2 0 0 1 7.9 6h8.2A2 2 0 0 1 18 7.5l2 5V16M4 16h16M4 16v2.5M20 16v2.5M4.5 12.5h15"/><circle cx="7.5" cy="14.3" r=".6"/><circle cx="16.5" cy="14.3" r=".6"/></svg>',
    "glass": '<svg viewBox="0 0 24 24"><path d="M6 4h12l-1.2 6.5a4.9 4.9 0 0 1-9.6 0L6 4ZM12 15v5M8.5 20h7M6.6 7.5h10.8"/></svg>',
    "heart2": '<svg viewBox="0 0 24 24"><path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.5 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10Z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24"><rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="m4.5 7.5 7.5 6 7.5-6"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 20.5s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 8a4.3 4.3 0 0 1 7.5 2.5c0 5.4-7.5 10-7.5 10Z"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4 6a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-5.2L7 21v-4a3 3 0 0 1-3-3V6Z"/></svg>',
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M22 12a10 10 0 1 0-11.56 9.88v-6.99H7.9V12h2.54V9.8c0-2.5 1.49-3.89 3.78-3.89 1.09 0 2.24.2 2.24.2v2.46h-1.26c-1.24 0-1.63.77-1.63 1.56V12h2.78l-.44 2.89h-2.34v6.99A10 10 0 0 0 22 12Z"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.2" cy="6.8" r="1.2" fill="currentColor"/></svg>',
    "full": _s("M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"),
    "copy": _s("M9 9h10v11H9zM5 15V4h10"),
    "info": _s("M12 11v6M12 7.6v.2M3.5 12a8.5 8.5 0 1 0 17 0 8.5 8.5 0 0 0-17 0Z"),
    "dl": _s("M12 4v11m0 0-4-4m4 4 4-4M5 19.5h14"),
    "print": _s("M7 8V4h10v4M7 17H5.5A1.5 1.5 0 0 1 4 15.5v-6A1.5 1.5 0 0 1 5.5 8h13A1.5 1.5 0 0 1 20 9.5v6a1.5 1.5 0 0 1-1.5 1.5H17M7 13.5h10V20H7z"),
    "rss": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" d="M5 11a8 8 0 0 1 8 8M5 5a14 14 0 0 1 14 14"/><circle cx="6" cy="18" r="1.6" fill="currentColor"/></svg>',
}


def ico(name, px=18):
    """Icon mit fester Größe (für Textlinks)."""
    return I[name].replace("<svg", f'<svg width="{px}" height="{px}"', 1)


EV = EVENT["event"]
SITE = EVENT.get("site", {"url": "", "noindex": False})
ALERT = EVENT.get("alert", {})
EB = (EVENT.get("history") or {}).get("vol2EarlyBird")          # Early-Bird-Preis Vol. II (zur Orientierung), kann fehlen
PRICE_DE = f" Als Anhaltspunkt: Early-Bird-Tickets für Vol. II kosteten <b>{EB} €</b>." if EB else ""
PRICE_EN = f" As a guide: early-bird tickets for Vol. II were <b>€{EB}</b>." if EB else ""
ROBOTS = '\n<meta name="robots" content="noindex">' if SITE.get("noindex") else ""
MAIL = EV["contact"]
FB, IG = EV["facebookGroup"], EV["instagram"]
MAIL_WBR = MAIL.replace("@", "@<wbr>")          # Umbruchstelle hinter dem @, falls die Zeile zu schmal ist
SUBJ_DE, SUBJ_EN = "Bitte Bescheid geben: Soul meets Heide Vol. III", "Soul meets Heide Vol. III: please notify me"
BODY_DE = "Hallo Kerstin,\r\n\r\nbitte gib mir Bescheid, sobald Termin und Vorverkauf für Soul meets Heide Vol. III feststehen.\r\n\r\nViele Grüße"
BODY_EN = "Hi Kerstin,\r\n\r\nplease let me know as soon as the date and ticket sales for Soul meets Heide Vol. III are announced.\r\n\r\nBest wishes"
CLIP_S = int(EVENT.get("site", {}).get("clipSeconds", 12))        # Länge des Story-Clips (hero-loop-p.mp4)
FILM_MB = int(round(os.path.getsize(os.path.join(SITE_DIR, "assets", "video", "film-480.mp4")) / 1e6))        # Größe der Handy-Fassung des Films
GH_PRIV_EN = '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">privacy statement</a>'
HOTEL_URL = "https://heide-hotel-reinstorf.de/"
HOTEL_URL_EN = "https://heide-hotel-reinstorf.de/en/"
HOTEL_MAIL = "info@heide-hotel-reinstorf.de"
BAHN, BAHN_EN = "https://www.bahn.de/", "https://int.bahn.de/en"
TAXI = "https://www.google.com/maps/search/?api=1&query=Taxi+L%C3%BCneburg"
LUENEBURG = "https://www.lueneburg.info/"
V1_DJS = (EVENT.get("history") or {}).get("vol1DJs") or []          # Namen der DJs der Premiere, sobald sie eingetragen sind
HOTEL_TEL, HOTEL_TEL_SHOW = "+4941378090", "04137 8090"
MAPS = "https://www.google.com/maps/search/?api=1&query=Event-Fabrik+Bardowick%2C+Viti-Furth+2%2C+21357+Bardowick"
MAPS_HOTEL = "https://www.google.com/maps/search/?api=1&query=Heide+Hotel+Reinstorf%2C+Alte+Schulstra%C3%9Fe+6%2C+21400+Reinstorf"
FB_ALBUM = "https://www.facebook.com/groups/1696045967972162/posts/2153499962226758/"
EVENTIM_DIRECT = f'https://www.eventim-light.com/de/a/{EV["eventim"]["account"]}/'
WEBCAL = re.sub(r"^https?://", "webcal://", SITE.get("url", "")) + "soul-meets-heide.ics"
GCAL = "https://calendar.google.com/calendar/render?cid=" + q(WEBCAL)
PHONE = EV.get("phone") if EV.get("showPhone") else None
PHONE_TEL = re.sub(r"[^+\d]", "", EV.get("phone") or "")
PHONE_DE = re.sub(r"^\+49 ?", "0", EV.get("phone") or "")

# ------------------------------------------------------------------ Logo-Bausteine
WORD = LOGO["word"]


def first_x(d):
    m = re.match(r"M\s*([-\d.]+)", d)
    return float(m.group(1)) if m else 0


WORD_SORTED = sorted(WORD, key=first_x)
WORD_VB = "52 886 1160 228"
ICON_VB = "239 288 768 768"


def icon_inner(junipers=False):
    c = LOGO["colors"]
    cx, cy = LOGO["center"]
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for r in (210, 277, 343))
    jun = f'<path fill="{c["night"]}" d="{" ".join(LOGO["jun"])}"/>' if junipers else ""
    return (f'<defs><clipPath id="icC"><circle cx="623" cy="672" r="384"/></clipPath><clipPath id="icH"><path d="{LOGO["clip"]}"/></clipPath></defs>'
            f'<g clip-path="url(#icC)"><rect x="200" y="250" width="860" height="860" fill="{c["night"]}"/><g clip-path="url(#icH)">'
            f'<g fill="none" stroke="{c["orchid"]}" stroke-width="26">{rings}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="135" fill="{c["pink"]}"/><circle cx="{cx}" cy="{cy}" r="27" fill="{c["night"]}"/></g>'
            f'<rect x="200" y="842" width="860" height="260" fill="{c["hillF"]}"/>'
            f'<path fill="{c["hillR"]}" d="{" ".join(LOGO["hillA"])}"/><path fill="{c["hillL"]}" d="{" ".join(LOGO["hillB"])}"/>'
            f'<path fill="{c["hillF"]}" d="{" ".join(LOGO["hillC"])}"/>{jun}</g>')


SPRITE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
          f'<symbol id="smh-word" viewBox="{WORD_VB}"><path fill="currentColor" d="{" ".join(WORD)}"/></symbol>'
          f'<symbol id="smh-icon" viewBox="{ICON_VB}">{icon_inner()}</symbol>'
          '</defs></svg>')


def icon_use(cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 768 768" aria-hidden="true"><use href="#smh-icon" width="768" height="768"/></svg>'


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
    R, qq, y = 36, 7, -566
    star = f'M0,{y - R}Q{qq},{y - qq} {R},{y}Q{qq},{y + qq} 0,{y + R}Q{-qq},{y + qq} {-R},{y}Q{-qq},{y - qq} 0,{y - R}Z'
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
        x, y = rnd.uniform(2, 98), rnd.uniform(3, 52)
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

# ------------------------------------------------------------------ Zeitstrahl (Premiere 2025)
DT = f"D{NB}Train"
CAP = {  # id: (Bildunterschrift de, en, Alt de, Alt en)
    "1816": ("Das Licht geht an. Noch ist der Saal leer.", "The lights come on. The room is still empty.", "Pinkes Neonschild „Let’s Dance!“ an einer lila angestrahlten Wand", "Pink neon sign reading “Let’s Dance!” on a purple-lit wall"),
    "1832": ("Getränke kalt stellen. Gleich geht’s los.", "Drinks on ice. Almost time.", "Zwei Frauen stellen Flaschen in einen Kühler, davor lila Luftballons", "Two women putting bottles into a cooler, purple balloons in front"),
    "1915": ("Die Hausordnung.", "House rules.", "Rotes Neonschild „Follow the call of the discoball“ an einer dunklen Wand", "Red neon sign reading “Follow the call of the discoball” on a dark wall"),
    "1916": ("Ankommen. Mantel auf, Lächeln an.", "Arriving. Coat open, smile on.", "Ein Gast mit Hut öffnet lachend seinen Mantel", "A guest in a hat opens his coat, laughing"),
    "1920": ("Derselbe Ruf, noch einmal in Lila.", "The same call, once more in purple.", "Neonschild „Follow the call of the discoball“ in pinkem Licht", "Neon sign “Follow the call of the discoball” in pink light"),
    "2005": ("Bitte lächeln – vor der Blumenwand.", "Smile, please — at the flower wall.", "Jemand hält eine Kamera hoch, dahinter lachen zwei Gäste vor einer pinken Blumenwand", "Someone holding up a camera, two guests laughing behind it in front of a pink flower wall"),
    "2022": ("Am Pult wird schon gelacht.", "Laughter at the decks already.", "Zwei Männer lachen am DJ-Pult", "Two men laughing at the DJ booth"),
    "2036": ("Festhalten, was sich nicht festhalten lässt.", "Trying to capture what can’t be captured.", "Eine Frau filmt mit dem Handy, hinter ihr ein Mann mit Hut", "A woman filming with her phone, a man in a hat behind her"),
    "2055": ("Der Kreis geht auf.", "The circle opens.", "Schwarz-Weiß: ein Tänzer im Kopfstand, die Gäste stehen im Kreis und filmen", "Black and white: a dancer in a headstand, guests in a circle around him"),
    "2059": ("Am Pult wird aufgedreht.", "Turning it up at the decks.", "DJ mit Kopfhörern am Mischpult, dahinter die Gäste", "DJ with headphones at the mixer, guests behind him"),
    "2114": ("Regler hoch.", "Faders up.", "Nahaufnahme eines leuchtenden DJ-Mischpults", "Close-up of a glowing DJ mixer"),
    "2115": ("Auf uns.", "Here’s to us.", "Zwei Frauen Arm in Arm, eine hält ein Weinglas", "Two women arm in arm, one holding a glass of wine"),
    "2116": ("Mittendrin.", "Right in the middle of it.", "Schwarz-Weiß: eine Frau lacht mitten in der tanzenden Menge", "Black and white: a woman laughing in the middle of the dancing crowd"),
    "2117": ("Dieses Gesicht, wenn dein Lied kommt.", "That face when your song comes on.", "Ein Paar tanzt strahlend in magentafarbenem Licht", "A couple dancing and beaming in magenta light"),
    "2119": ("Fächer raus – es wird warm.", "Fans out — it’s getting warm.", "Eine Frau mit Fächer lacht auf der Tanzfläche", "A woman with a hand fan laughing on the dance floor"),
    "2119b": ("Einmal im Jahr. Dann aber richtig.", "Once a year. And then we go all in.", "Schwarz-Weiß: zwei Frauen umarmen sich innig in der Menge", "Black and white: two women hugging tightly in the crowd"),
    "2207": ("Kein Platz mehr auf der Tanzfläche. Genau richtig.", "No room left on the floor. Just right.", "Volle Tanzfläche in buntem Licht, eine Frau im weißen Kleid tanzt", "A packed dance floor in coloured light, a woman in a white dress dancing"),
    "2207b": ("Arme hoch.", "Hands up.", "Tanzende Frauen in blauem Licht", "Women dancing in blue light"),
    "2212": ("Der Saal leuchtet.", "The room is glowing.", "Blick über die volle Tanzfläche mit Lichtsternen und bunten Strahlen", "View across the packed dance floor with starbursts of coloured light"),
    "2217": ("Alle singen mit.", "Everybody sings along.", "Schwarz-Weiß: eine Gruppe singt ausgelassen neben dem DJ-Pult", "Black and white: a group singing along next to the DJ booth"),
    "2302": (f"{DT} auf der Bühne.", f"{DT} on stage.", f"Bühne mit Discokugel und Banner, {DT} singt, davor das Publikum", f"Stage with mirror ball and banner, {DT} singing, the crowd in front"),
    "2309": ("Hautnah. So nah kommt man einer Legende selten.", "Up close. You rarely get this near to a legend.", f"{DT} mit Mikrofon vor blauem Vorhang", f"{DT} with a microphone in front of a blue curtain"),
    "2319": ("Peace, Lüneburg.", "Peace, Lüneburg.", f"{DT} zeigt das Peace-Zeichen über den Köpfen des Publikums", f"{DT} giving the peace sign above the heads of the crowd"),
    "2331": ("Blick von der Bühne in den Saal.", "The view from the stage.", "Schwarz-Weiß: Blick von der Bühne auf jubelnde Gäste", "Black and white: view from the stage onto cheering guests"),
    "0016": ("Nach der Show: Autogramme statt Abgang.", "After the show: autographs, not a quick exit.", f"Schwarz-Weiß: {DT} gibt Autogramme, Gäste fotografieren", f"Black and white: {DT} signing autographs while guests take photos"),
    "0019": ("Noch eins fürs Handy.", "One more for the phone.", f"Ein Gast fotografiert mit dem Handy eine Besucherin mit {DT}", f"A guest photographing a visitor with {DT} on his phone"),
    "0019b": ("Ein Foto für die Ewigkeit.", "One for the album.", f"Eine Besucherin und {DT} lachen in eine Handykamera", f"A visitor and {DT} laughing into a phone camera"),
    "0057": ("Blick vom DJ-Pult.", "View from the decks.", "Zwei DJs von hinten, davor die Tanzfläche im Licht der Discokugel", "Two DJs from behind, the dance floor in mirror-ball light beyond"),
    "0057b": ("Kurz vor eins. Es wird noch getanzt.", "Almost one a.m. Still dancing.", "Zwei DJs von hinten, tanzende Gäste im Licht der Discokugel", "Two DJs from behind, guests dancing in mirror-ball light"),
    "0057c": ("Die Tanzfläche gibt nicht nach.", "The floor won’t let up.", "DJ-Pult, dahinter tanzende Gäste vor der Bühne", "DJ booth with guests dancing in front of the stage"),
    "0058": ("Wer legt als Nächster auf?", "Who’s on next?", "Zwei DJs am Pult, einer zeigt lachend auf den anderen", "Two DJs at the decks, one pointing at the other and laughing"),
    "0058b": ("Letzte Platte? Noch lange nicht.", "Last record? Not even close.", "Zwei DJs lachen am Pult in lila Licht", "Two DJs laughing at the decks in purple light"),
}
CH = {1: ("Ankommen", "Arriving"), 2: ("Warm-up", "Warm-up"), 3: ("Tanzfläche", "Dance floor"), 4: (f"Live: {DT}", f"Live: {DT}"), 5: ("Nach Mitternacht", "After midnight")}
ROWS = [   # die Fotos, die die Nacht erzählen, in der Reihenfolge ihrer Aufnahme; alle 32 stehen in der Galerie.
           # "more": nur auf Tablet und Rechner im Zeitstrahl (auf dem Handy bleibt er kürzer; das Foto steht in der Galerie)
    (1, "trio", [("1816", {}), ("1832", {"more": 1}), ("1916", {})]),
    (2, "solor", [("2005", {"more": 1})]),
    (2, "full", [("2055", {})]),
    (3, "solol", [("2117", {"more": 1})]),
    (3, "full", [("2119b", {})]),
    (3, "solor", [("2212", {})]),
    (4, "full", [("2302", {})]),
    (4, "mixl", [("2309", {"ar": "4/5", "pos": "34% 50%"}), ("2331", {"more": 1})]),
    (5, "full", [("0016", {})]),
    (5, "duo", [("0019b", {"more": 1}), ("0057b", {})]),
]
RANGE = {1: "18:16 – 19:16", 2: "20:05 – 20:55", 3: "21:17 – 22:12", 4: "23:02 – 23:31", 5: "00:16 – 00:57"}
N_TIMELINE = sum(len(r[2]) for r in ROWS)
N_MORE = sum(1 for r in ROWS for _, o in r[2] if o.get("more"))
_order = [pid for r in ROWS for pid, _ in r[2]]
assert _order == sorted(_order, key=lambda x: int(x[:2]) * 60 + int(x[2:4]) + (1440 if int(x[:2]) < 12 else 0)), "Zeitstrahl nicht chronologisch"
SIZES = {"full": "(min-width:1000px) 72vw, 100vw", "duo": "(min-width:1000px) 36vw, 92vw", "duop": "(min-width:1000px) 27vw, 46vw", "trio": "(min-width:1000px) 24vw, 46vw",
         "mixr": "(min-width:1000px) 44vw, 92vw", "mixl": "(min-width:1000px) 44vw, 92vw", "solo": "(min-width:1000px) 36vw, 72vw", "solor": "(min-width:1000px) 46vw, 92vw", "solol": "(min-width:1000px) 46vw, 92vw"}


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
    return (f'<figure class="m{" m--more" if opt.get("more") else ""} reveal" data-t="{tmin(pid)}" data-ch="{esc(CH[ch][0])}" data-ch-en="{esc(CH[ch][1])}" style="--c1:{m["c1"]};--c2:{m["c2"]}">'
            f'<button class="m__pic" type="button" data-lb="a:{pid}" style="--ar:{ar}{pos}" aria-label="{esc("Foto vergrößern: " + alt)}" data-en-aria-label="{esc("Enlarge photo: " + alt_en)}">'
            f'{img("photos", pid, SIZES[layout], alt, alt_en)}</button>'
            f'<figcaption><time>{tlabel(pid)}</time><span{en(cap_en)}>{cap}</span></figcaption></figure>')


def span_of(ch, phone):
    """Zeitspanne eines Kapitels: aller Fotos oder nur derer, die auch auf dem Handy im Zeitstrahl stehen."""
    ids = [pid for c, _, items in ROWS if c == ch for pid, o in items if not (phone and o.get("more"))]
    a, b = tlabel(ids[0]), tlabel(ids[-1])
    return a if a == b else f"{a} – {b}"


def timeline():
    out, last = [], 0
    for ch, layout, items in ROWS:
        if ch != last:
            out.append(f'<header class="chapter reveal" data-chapter="{ch}"><b{en("Chapter " + str(ch))}>Kapitel {ch}</b><h3{en(CH[ch][1])}>{CH[ch][0]}</h3><span><span class="rng rng--all">{span_of(ch, False)}</span><span class="rng rng--phone">{span_of(ch, True)}</span></span></header>')
            last = ch
        only_more = all(o.get("more") for _, o in items)
        out.append(f'<div class="row row--{layout}{" row--more" if only_more else ""}">' + "".join(moment(pid, ch, layout, opt) for pid, opt in items) + "</div>")
    return "\n".join(out)


# ------------------------------------------------------------------ Album Vol. II (Standbilder aus dem Film)
CAP2 = {  # id: (de, en, alt de, alt en)
    "neon-music": ("„The music sounds better with you.“", "“The music sounds better with you.”", "Pinkes Neonschild „The music sounds better with you“", "Pink neon sign reading “The music sounds better with you”"),
    "entrance": ("Ankommen an der Event-Fabrik.", "Arriving at the Event-Fabrik.", "Zwei Gäste gehen auf den lila beleuchteten Eingang zu", "Two guests walking towards the purple-lit entrance"),
    "bar": ("Die Bar schenkt ein.", "Drinks at the bar.", "An der Bar wird Wein eingeschenkt", "Wine being poured at the bar"),
    "spritz": ("Erst mal anstoßen.", "First, a toast.", "Ein Glas mit rotem Drink auf einem Stehtisch, dahinter Gäste", "A glass with a red drink on a high table, guests behind"),
    "pan": ("Warmes aus der großen Pfanne.", "Something hot from the big pan.", "In einer großen, dampfenden Pfanne wird Essen gewendet", "Food being turned in a large steaming pan"),
    "jacket": ("Die Team-Jacke.", "The team jacket.", "Jacke mit gesticktem Soul-meets-Heide-Logo, von hinten gesehen", "A jacket with the embroidered Soul meets Heide logo, seen from behind"),
    "djs": ("Gute Laune am Pult.", "High spirits at the decks.", "Zwei Männer lachen und zeigen in die Kamera, einer in weißer Kapitänsuniform", "Two men laughing and pointing at the camera, one in a white captain’s uniform"),
    "captain-up": ("Der Captain hebt ab.", "The Captain takes off.", "Ein DJ in Kapitänsuniform reißt am Pult die Arme hoch", "A DJ in a captain’s uniform throwing his arms up at the decks"),
    "decks": ("Hand am Regler.", "Hands on.", "Hand am Jogwheel eines DJ-Controllers", "A hand on the jog wheel of a DJ controller"),
    "dj-crowd": ("Die Tanzfläche immer im Blick.", "Eyes on the dance floor.", "Ein DJ mit weißem Haar am Pult, dahinter die Gäste", "A white-haired DJ at the decks, guests behind him"),
    "clap-up": ("Hände über den Kopf.", "Hands above your head.", "Eine Besucherin klatscht mit erhobenen Armen", "A guest clapping with her arms raised"),
    "dancing": ("Back to Disco.", "Back to Disco.", "Tanzende Gäste in buntem Licht", "Guests dancing in coloured light"),
    "smile": ("Dieses Lächeln.", "That smile.", "Eine Besucherin lächelt in rotem Licht", "A guest smiling in red light"),
    "ball": ("Sie dreht sich die ganze Nacht.", "It turns all night.", "Discokugel in violetten Lichtstrahlen", "Mirror ball in violet beams of light"),
    "neon-call": ("Die Hausordnung gilt weiter.", "House rules still apply.", "Neonschild „Follow the call of the discoball“, daneben Discokugeln", "Neon sign “Follow the call of the discoball” next to mirror balls"),
    "floor": ("Blick über die Tanzfläche.", "Looking across the dance floor.", "Blick über die volle Tanzfläche", "View across the packed dance floor"),
    "singer-mic": ("Am Mikrofon.", "At the microphone.", "Ein Sänger in Uniformjacke singt ins Mikrofon", "A singer in a braided jacket singing into the microphone"),
    "singer-vest": ("Mit vollem Einsatz.", "All in.", "Ein Mann mit Brille und Weste gestikuliert begeistert", "A man in glasses and a waistcoat gesturing with enthusiasm"),
    "stage": ("Alle drei in Bewegung.", "All three on the move.", "Drei Sänger tanzen auf der Bühne", "Three singers dancing on stage"),
    "mic-crowd": ("Kerstin am Bühnenrand.", "Kerstin at the edge of the stage.", "Gastgeberin Kerstin Schütte lacht am Bühnenrand, vor ihr ein Mikrofon", "Host Kerstin Schütte laughing at the edge of the stage, a microphone held out to her"),
    "trio": (f"Omar, Junior und Don{NB}E: The British Collective.", f"Omar, Junior and Don{NB}E: The British Collective.", "The British Collective zu dritt auf der Bühne", "The British Collective, three singers on stage"),
    "singer-blue": ("Blaue Stunde.", "Blue hour.", "Ein Sänger in blauem Bühnenlicht", "A singer in blue stage light"),
    "phone": ("Für später.", "For later.", "Ein Gast filmt die Bühne mit dem Handy", "A guest filming the stage on a phone"),
    "clap": ("Applaus.", "Applause.", "Eine Besucherin klatscht und lacht", "A guest clapping and laughing"),
    "hat": ("Ganz Ohr.", "All ears.", "Eine Besucherin mit Hut schaut lächelnd zur Bühne", "A guest in a hat smiling towards the stage"),
    "hug": ("Eine feste Umarmung für die Gastgeberin.", "A big hug for the host.", "Kerstin Schütte wird auf der Bühne fest umarmt", "Kerstin Schütte being hugged tightly on stage"),
    "hands": ("Hände hoch.", "Hands up.", "Eine Besucherin von hinten mit erhobenen Armen", "A guest from behind with her arms raised"),
    "arms": ("Arme hoch im Scheinwerferlicht.", "Arms up in the spotlights.", "Tanzende Gäste mit erhobenen Armen im Licht der Scheinwerfer", "Guests dancing with their arms in the air in the spotlights"),
    "sneakers": ("Tanzschuhe.", "Dancing shoes.", "Glitzernde Sneaker auf der Tanzfläche", "Sparkling sneakers on the dance floor"),
    "absolut": ("Absolut Soul an den Decks.", "Absolut Soul on the decks.", "Ein DJ von hinten im Shirt mit der Aufschrift „Absolut Soul“", "A DJ from behind in a shirt reading “Absolut Soul”"),
    "crowd-stage": ("Blick zur Bühne.", "Looking towards the stage.", "Das Publikum von hinten, vorn die beleuchtete Bühne", "The crowd from behind with the lit stage beyond"),
    "joy": ("So sieht Glück aus.", "This is what happy looks like.", "Eine Besucherin mit großer Brille lacht", "A guest in large glasses laughing"),
}
VOL2 = IMG.get("vol2_order", [])
V2CH = [  # (Titel de, en, Text de, en, drei Bilder, Stimme aus dem Film oder None: (Zitat, Übersetzung fürs Deutsche oder None, englisch, wer de, wer en))
    ("Ankommen", "Arriving", "Durch den beleuchteten Eingang, dann erst mal anstoßen.", "In through the lit entrance, then straight to a first toast.", ["entrance", "neon-music", "spritz"],
     ("„Das ist ein wunderbares Event hier. Wenn du reinkommst: eine schöne Atmosphäre.“", None, "“This is a wonderful event. When you walk in: such a lovely atmosphere.”", "Eine Stimme im Film", "A voice in the film")),
    ("An den Decks", "At the decks", "Akim B, Jon Jules und Captain Funk legen auf.", "Akim B, Jon Jules and Captain Funk on the decks.", ["djs", "captain-up", "dj-crowd"], None),
    ("Tanzfläche", "Dance floor", "Der Saal füllt sich, die Arme gehen hoch.", "The room fills up and the arms go up.", ["floor", "clap-up", "arms"], None),
    ("Live: The British Collective", "Live: The British Collective", f"Omar, Junior und Don{NB}E auf der Bühne.", f"Omar, Junior and Don{NB}E on stage.", ["trio", "singer-mic", "stage"],
     ("“The British Collective really enjoyed it tonight.”", "„The British Collective hat diesen Abend wirklich genossen.“", "“The British Collective really enjoyed it tonight.”", "The British Collective im Film", "The British Collective in the film")),
    ("Zum Schluss", "At the end", "Kerstin am Bühnenrand, das Mikro vor sich. Dann eine feste Umarmung.", "Kerstin at the edge of the stage, the microphone in front of her. Then a big hug.", ["mic-crowd", "hug", "joy"],
     ("„Beim nächsten Mal müsst ihr dabei sein.“", None, "“Next time you have to be there.”", "Eine Stimme im Film", "A voice in the film")),
]


def vol2_chapters():
    out = []
    for n, (t, t_en, txt, txt_en, pics, say) in enumerate(V2CH, 1):
        tiles = []
        for i, vid in enumerate(pics):
            cap, cap_en, alt, alt_en = CAP2[vid]
            sizes = "(min-width:860px) 62vw, 86vw" if i == 0 else "(min-width:860px) 31vw, 86vw"
            tiles.append(f'<figure class="v2__pic{" v2__pic--big" if i == 0 else ""}"><button type="button" data-lb="b:{vid}" aria-label="{esc("Bild vergrößern: " + alt)}" data-en-aria-label="{esc("Enlarge picture: " + alt_en)}">'
                         f'{img("vol2", vid, sizes, alt, alt_en)}</button><figcaption{en(cap_en)}>{cap}</figcaption></figure>')
        quote = ""
        if say:
            qd, tr, qe, who, who_en = say
            lang = ' lang="en"' if tr else ""
            trl = f'<p class="v2__tr" lang="de">{tr}</p>' if tr else ""
            quote = f'<blockquote class="v2__say"><p{lang}{en(qe)}>{qd}</p>{trl}<footer{en(who_en)}>{who}</footer></blockquote>'
        out.append(f'<article class="v2 reveal"><header class="v2__head"><b{en("Chapter " + str(n))}>Kapitel {n}</b><h3{en(t_en)}>{t}</h3><p{en(txt_en)}>{txt}</p>{quote}</header>'
                   f'<div class="v2__pics" tabindex="0" role="group" aria-label="{esc("Bilder zu Kapitel " + str(n) + ": " + t)}" data-en-aria-label="{esc("Pictures for chapter " + str(n) + ": " + t_en)}">{"".join(tiles)}</div></article>')
    return "\n".join(out)


def gallery_data():
    a = [{"id": pid, "t": tlabel(pid), "de": CAP[pid][0], "en": CAP[pid][1], "s": IMG["photos"][pid]["sizes"], "w": IMG["photos"][pid]["w"], "h": IMG["photos"][pid]["h"]} for pid in IMG["photos"]]
    b = [{"id": vid, "t": "", "de": CAP2[vid][0], "en": CAP2[vid][1], "s": IMG["vol2"][vid]["sizes"], "w": IMG["vol2"][vid]["w"], "h": IMG["vol2"][vid]["h"]} for vid in VOL2]
    return {"a": {"dir": "assets/img/photos/p", "items": a}, "b": {"dir": "assets/img/vol2/", "items": b}}


# ------------------------------------------------------------------ Herkunft (Luftlinie nach Lüneburg)
BARDOWICK = (53.25, 10.41)          # Lüneburg: beide Veranstaltungsorte liegen direkt vor der Stadt


def km(lat, lon):
    la1, lo1, la2, lo2 = map(math.radians, (BARDOWICK[0], BARDOWICK[1], lat, lon))
    a = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


ORIGINS = [("Flensburg", "Flensburg", km(54.78, 9.44)), ("Dresden", "Dresden", km(51.05, 13.74)), ("Aachen", "Aachen", km(50.78, 6.08)),
           ("Garmisch", "Garmisch", km(47.49, 11.10)), ("London", "London", km(51.51, -0.13)), ("Manchester", "Manchester", km(53.48, -2.24)),
           ("Südafrika", "South Africa", 9000)]


def origins():
    """Balken maßstäblich bis 1.000 km; Südafrika bekommt einen sichtbar unterbrochenen Balken."""
    rows = []
    for i, (de, en_, d) in enumerate(ORIGINS):
        far = d >= 5000
        v = 1.0 if far else d / 1000
        r = int(round(d / 10.0)) * 10
        mi = int(round(d * 0.621371 / 10.0)) * 10
        label, label_en = f"{r:,}".replace(",", ".") + " km", f"{mi:,} miles"
        if far:
            label, label_en = "9.000 km", "5,600 miles"
        rows.append(f'<li class="{"is-far" if far else ""}" style="--v:{v:.3f};--i:{i}"><b{en(en_)}>{de}</b><span class="origins__bar"><i></i></span><span class="num"{en(label_en)}>{label}</span></li>')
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
        long_ = len(p["de"]) > 300
        body_cls = "post__body" + (" is-clamped" if long_ else "")
        more = f'<button class="post__more" type="button" aria-expanded="false"{en("Read more")}>Weiterlesen</button>' if long_ else ""
        extra = f'<a class="stat" href="{esc(p["url"])}" target="_blank" rel="noopener"{en(p["extra_en"])}>{esc(p["extra_de"])}</a>' if p.get("extra_de") else ""
        com = f'<span class="stat">{I["chat"]}<span class="num">{p["comments"]}</span></span>' if p.get("comments") else ""
        if p.get("album"):
            extra += f'<button class="stat stat--btn" type="button" data-lb="b:{VOL2[0]}" data-lb-grid-open{en("32 pictures of the night, right here")}>32 Bilder vom Abend gleich hier</button>'
        out.append(
            f'<article class="post{" post--lead" if lead else ""} reveal" style="--d:{i % 3}">'
            f'<header class="post__head"><span class="post__ava"><img src="assets/img/brand/kerstin-420.webp" width="88" height="88" alt="" loading="lazy" decoding="async"></span>'
            f'<span class="post__who"><b>Kerstin Schütte</b><span><span{en("Host")}>Gastgeberin</span> · <time datetime="{p["date"]}"{en(den)}>{dde}</time></span></span>'
            f'<span class="post__fb">{I["fb"]}</span></header>'
            f'<p class="{body_cls}"{en(p["en"])}>{esc(p["de"])}</p>{more}'
            f'<footer class="post__foot"><span class="stat">{I["heart"]}<span class="num">{p["reactions"]}</span></span>{com}{extra}'
            f'<a class="post__link" href="{esc(p["url"])}" target="_blank" rel="noopener"{en("View on Facebook")}>Auf Facebook ansehen</a></footer></article>')
    return "\n".join(out)


# ------------------------------------------------------------------ Karte
def route_svg():
    hh, bw, lg, rs = (40, 58), (200, 150), (218, 214), (352, 206)
    return (f'<svg viewBox="0 0 440 290" role="img" aria-label="Lageskizze: Hamburg, Bardowick, Lüneburg und Reinstorf. Der Shuttle fuhr 2026 vom Heide Hotel in Reinstorf zur Event-Fabrik in Bardowick." data-en-aria-label="Sketch map: Hamburg, Bardowick, Lüneburg and Reinstorf. In 2026 the shuttle ran from the Heide Hotel in Reinstorf to the Event-Fabrik in Bardowick." style="--len:100">'
            f'<path class="rt-line" d="M{hh[0]},{hh[1]} C104,70 158,104 {bw[0]},{bw[1]}"/>'
            f'<path class="rt-main" pathLength="100" d="M{rs[0]},{rs[1]} C330,146 268,126 {bw[0]},{bw[1]}"/>'
            f'<circle class="pt" cx="{hh[0]}" cy="{hh[1]}" r="7"/><circle class="pt" cx="{lg[0]}" cy="{lg[1]}" r="6"/><circle class="pt" cx="{rs[0]}" cy="{rs[1]}" r="6"/>'
            f'<circle class="star" cx="{bw[0]}" cy="{bw[1]}" r="11"/><circle cx="{bw[0]}" cy="{bw[1]}" r="20" fill="none" stroke="#FD0D91" stroke-width="2" opacity=".5"/>'
            f'<text x="30" y="24">Hamburg</text><text class="sm" x="30" y="43"{en("about 45 km · 28 miles")}>rund 45 km</text>'
            f'<text class="hot" x="176" y="142" text-anchor="end">Bardowick</text><text class="sm" x="176" y="162" text-anchor="end">Event-Fabrik</text>'
            f'<text x="206" y="244" text-anchor="end">Lüneburg</text><text class="sm" x="206" y="262" text-anchor="end"{en("6 km")}>6 km</text>'
            f'<text x="352" y="240" text-anchor="middle">Reinstorf</text><text class="sm" x="352" y="260" text-anchor="middle">Heide Hotel</text>'
            f'<text class="sm bus" x="436" y="108" text-anchor="end"{en("Shuttle 2026 · about 20 km")}>Shuttle 2026 · rund 20 km</text>'
            f'</svg>')


# ------------------------------------------------------------------ Bausteine
def card(no, tag, tag_en, title, title_en, body, body_en, links="", cid="", cls=""):
    """Infokarte. Vorn steht, wofür die Angabe gilt: ein Jahr, „Bisher“ oder „Vol. III“ (als Paar: deutsch, englisch)."""
    i = f' id="{cid}"' if cid else ""
    lead = f"<b{en(no[1])}>{no[0]}</b>" if isinstance(no, tuple) else (f"<b>{no}</b>" if no else "")
    return (f'<article class="card{" " + cls if cls else ""} reveal"{i}><p class="card__tag">{lead}<span{en(tag_en)}>{tag}</span></p>{T("h3", title, title_en)}{body if body.startswith("<") else T("p", body, body_en)}'
            f'{"<div class=card__links>" + links + "</div>" if links else ""}</article>')


def yt(query, title):
    """Songtitel zum Reinhören: führt zur YouTube-Suche (nur ein Link, es wird nichts eingebettet).
    Das Abspiel-Dreieck hängt am ersten Wort, damit es am Zeilenende nie allein steht."""
    first, _, rest = title.partition(" ")
    rest = " " + rest if rest else ""
    de = f'<span class="listen__1">„{first}</span>{rest}“'
    en_ = f'<span class="listen__1">“{first}</span>{rest}”'
    return (f'<a class="listen" href="https://www.youtube.com/results?search_query={q(query)}" target="_blank" rel="noopener"'
            f'{en(en_)}>{de}</a>')


def alink(href, de, en_, icon="ext", ext=True, attrs=""):
    t = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="link-arrow" href="{href}"{t}{attrs}><span{en(en_)}>{de}</span>{ico(icon, 16)}</a>'


BC = "The British Collective · im Aftermovie 2026"
BC_EN = "The British Collective · in the 2026 aftermovie"
QUOTES = [
    # (Klasse, de, en, wer de, wer en, Übersetzung für die deutsche Seite oder None)
    ("q--big", f"Was für eine Nacht voller Glück, Musik und wunderbaren Menschen. {DT} hautnah erleben – einfach unglaublich.", f"What a night, full of happiness, music and wonderful people. Seeing {DT} up close — simply incredible.", "Petra · nach der Premiere 2025", "Petra · after the first night, 2025", None),
    ("", "Thank you Germany. You did not disappoint. We made great memories.", "Thank you Germany. You did not disappoint. We made great memories.", "Cheryl · nach der Premiere 2025", "Cheryl · after the first night, 2025", "Danke, Deutschland. Ihr habt nicht enttäuscht. Wir nehmen großartige Erinnerungen mit."),
    ("q--pink", "Soul is about togetherness, it’s about love … Soul meets Heide is the place to be.", "Soul is about togetherness, it’s about love … Soul meets Heide is the place to be.", BC, BC_EN, "Bei Soul geht es um Zusammenhalt, um Liebe … Soul meets Heide ist der Ort, an dem man sein muss."),
    ("pic:2116", "", "", "", "", None),
    ("", "Dieser Abend hat sich in unsere Köpfe gepflanzt. Wir werden uns sicher noch daran erinnern, wenn wir das 10. Jubiläum gemeinsam feiern.", "That night has taken root in our minds. We’ll surely still remember it when we celebrate the 10th anniversary together.", "Guido · nach der Premiere 2025", "Guido · after the first night, 2025", None),
    ("q--peach", "Menschen unterschiedlichen Alters, unterschiedlicher Nationalitäten kommen genau hier zusammen, feiern das Leben.", "People of different ages and different nationalities come together right here and celebrate life.", "Eine Stimme aus dem Aftermovie 2026", "A voice from the 2026 aftermovie", None),
    ("", "Eine tolle Party, mit tollen Leuten, noch tolleren DJs und einer noch viel tolleren Gastgeberin.", "A great party with great people, even greater DJs and an even greater host.", "Nicole · nach der Premiere 2025", "Nicole · after the first night, 2025", None),
    ("pic:2217", "", "", "", "", None),
    ("", "I think that most people who like soul music should come here every year, once a year, and just enjoy it.", "I think that most people who like soul music should come here every year, once a year, and just enjoy it.", BC, BC_EN, "Ich finde, die meisten, die Soulmusik mögen, sollten herkommen – jedes Jahr, einmal im Jahr – und es einfach genießen."),
]


def quotes():
    out = []
    for i, (c, de, en_, w, wen, tr) in enumerate(QUOTES):
        if c.startswith("pic:"):
            pid = c[4:]
            out.append(f'<figure class="q q--pic{" q--more" if i >= 5 else ""} reveal" style="--d:{i % 3}"><button type="button" data-lb="a:{pid}" aria-label="{esc("Foto vergrößern: " + CAP[pid][2])}" data-en-aria-label="{esc("Enlarge photo: " + CAP[pid][3])}">'
                       f'{img("photos", pid, "(min-width:900px) 30vw, 92vw", CAP[pid][2], CAP[pid][3])}</button></figure>')
            continue
        trl = f'<p class="q__tr" lang="de">{tr}</p>' if tr else ""
        lang = ' lang="en"' if tr else ""
        two = lambda x: "<b>{}</b><i>{}</i>".format(*x.split(" · ", 1)) if " · " in x else f"<b>{x}</b>"        # Name, darunter der Zusammenhang
        out.append(f'<blockquote class="q {c}{" q--more" if i >= 5 else ""} reveal" style="--d:{i % 3}"><p{lang}{en(en_)}>{de}</p>{trl}<footer><span{en(two(wen))}>{two(w)}</span></footer></blockquote>')
    return "".join(out)


# ------------------------------------------------------------------ Kopf, Fuß, Dialoge (auch für die Rechtsseiten)
NAV = [("#ueberblick", "Überblick", "At a glance"), ("#lineup", "Line-up", "Line-up"), ("#nacht", "Fotos 2025", "Photos 2025"), ("#vol2", "Bilder 2026", "Pictures 2026"),
       ("#team", "Team", "Team"), ("#anreise", "Anreise & Hotel", "Travel & hotel"), ("#news", "News", "News"), ("#tickets", "Tickets", "Tickets")]
MENU = [("#ueberblick", "Auf einen Blick", "At a glance"), ("#erwartet", "Was dich erwartet", "What to expect"), ("#lineup", "Line-up", "Line-up"),
        ("#nacht", "Fotos 2025", "Photos 2025"), ("#vol2", "Bilder 2026", "Pictures 2026"), ("#stimmen", "Stimmen", "Voices"), ("#team", "Kerstin & Team", "Kerstin & team"),
        ("#anreise", "Anreise & Hotel", "Travel & hotel"), ("#news", "News", "News"), ("#tickets", "Tickets", "Tickets"), ("#kontakt", "Kontakt", "Contact")]
LANG_BTNS = ('<div class="lang" role="group" aria-label="Sprache / Language"><button type="button" data-lang="de" aria-pressed="true" aria-label="Deutsch"><span>DE</span></button>'
             '<button type="button" data-lang="en" aria-pressed="false" aria-label="English"><span>EN</span></button></div>')
CALM_ICONS = f'<span class="calm-off ic">{I["pause"]}</span><span class="calm-on ic">{I["play"]}</span>'
CALM_WORDS = f'<span class="calm-off lbl"{en("Pause motion")}>Bewegung anhalten</span><span class="calm-on lbl"{en("Switch motion on")}>Bewegung einschalten</span>'


def head_html(title_de, title_en, desc_de, desc_en, extra_head="", base=""):
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Soul meets Heide", "url": "https://soulmeetsheide.com/",
          "description": "Lüneburgs Soul Night – Soul, Funk & Disco am Rand der Lüneburger Heide.", "email": MAIL, "sameAs": [FB, IG],
          "founder": {"@type": "Person", "name": "Kerstin Schütte"}}
    return f'''<!doctype html>
<html lang="de" class="no-js" data-state="{EV["state"]}">
<head>
<meta charset="utf-8">{base}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title data-en="{esc(title_en)}">{title_de}</title>
<meta name="description" content="{esc(desc_de)}" data-en-content="{esc(desc_en)}">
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
<link rel="alternate" type="application/rss+xml" title="Soul meets Heide – News" href="feed.xml">
<link rel="preload" href="assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>{extra_head}
<link rel="stylesheet" href="assets/css/main.css?v={VERSION}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{SPRITE}
<a class="skip" href="#inhalt"{en("Skip to content")}>Zum Inhalt springen</a>
'''


def header_html(home=""):
    """home = "" auf der Startseite, "./" auf den Rechtsseiten (dort ohne Skript für Alarm, Teilen und ruhige Ansicht)."""
    sub = bool(home)
    nav_html = "".join(f'<a href="{home}{h}"{en(e)}>{d}</a>' for h, d, e in NAV)
    menu_html = "".join(f'<a href="{home}{h}"><small>{i + 1:02d}</small><span{en(e)}>{d}</span></a>' for i, (h, d, e) in enumerate(MENU))
    if sub:
        alarm = f'<a class="head__cta btn" href="./?alarm=1#tickets" data-show="tba" aria-label="Sag mir Bescheid" data-en-aria-label="Notify me">{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></a>'
        calm = extras = main_btns = ""
    else:
        alarm = f'<button class="head__cta btn" type="button" data-alarm data-show="tba" aria-label="Sag mir Bescheid" data-en-aria-label="Notify me">{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button>'
        calm = f'<button class="head__calm" type="button" data-calm-toggle aria-pressed="false" aria-label="Bewegung anhalten oder einschalten" data-en-aria-label="Pause or resume motion" title="Bewegung anhalten / einschalten">{CALM_ICONS}{CALM_WORDS}</button>'
        extras = (f'<button class="btn btn--ghost btn--sm" type="button" data-calm-toggle aria-pressed="false">{CALM_ICONS}{CALM_WORDS}</button>'
                  f'<button class="btn btn--ghost btn--sm" type="button" data-share="infos">{I["share"]}<span{en("Send to friends")}>An Freunde schicken</span></button>'
                  f'<a class="btn btn--ghost btn--sm" href="#story">{I["dl"]}<span{en("For your story")}>Für deine Story</span></a>')
        main_btns = (f'<div class="menu__main"><button class="btn" type="button" data-alarm data-show="tba">{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button>'
                     f'<a class="btn" href="#tickets" data-show="onsale soldout">{I["ticket"]}<span>Tickets</span></a>'
                     f'<button class="btn btn--ghost" type="button" data-film>{I["play"]}<span{en("Watch the film")}>Film ansehen</span></button></div>')
    return f'''<header class="head{" is-stuck" if sub else ""}" data-on="{"paper" if sub else "night"}">
  <a class="head__logo" href="{home}#top" aria-label="Soul meets Heide – Startseite" data-en-aria-label="Soul meets Heide – home">{icon_use("ico")}{word_use("word")}</a>
  <nav class="head__nav" aria-label="Hauptnavigation" data-en-aria-label="Main navigation">{nav_html}</nav>
  {calm}
  {LANG_BTNS}
  {alarm}
  <a class="head__cta btn" href="{home}#tickets" data-show="onsale soldout" aria-label="Tickets">{I["ticket"]}<span>Tickets</span></a>
  <button class="head__menu" type="button" aria-label="Menü öffnen" data-en-aria-label="Open menu" aria-haspopup="dialog"><i></i><span{en("Menu")}>Menü</span></button>
</header>

<dialog class="menu" id="menu" aria-label="Menü" data-en-aria-label="Menu">
  <div class="menu__top"><a class="head__logo" href="{home}#top">{icon_use("ico")}{word_use("word")}</a><button class="menu__close" type="button" data-close aria-label="Menü schließen" data-en-aria-label="Close menu">✕</button></div>
  <nav class="menu__list">{menu_html}</nav>
  {main_btns}
  <div class="menu__foot">
    {LANG_BTNS}
    {extras}
    <a class="btn btn--ghost btn--sm menu__soc" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook-Gruppe" data-en-aria-label="Facebook group">{I["fb"]}<span>Facebook</span></a>
    <a class="btn btn--ghost btn--sm menu__soc" href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{I["ig"]}<span>Instagram</span></a>
  </div>
</dialog>
'''


def footer_html(home=""):
    sub = bool(home)
    share = "" if sub else f'<button class="btn btn--ghost btn--sm" type="button" data-share="page">{I["share"]}<span{en("Share this page")}>Seite teilen</span></button>'
    calm = "" if sub else f'<button type="button" class="foot__calm" data-calm-toggle aria-pressed="false">{CALM_WORDS}</button>'
    phone = f'<a class="foot__phone" href="tel:{PHONE_TEL}"{en(PHONE)}>{PHONE_DE}</a>' if PHONE else ""
    story = "".join(f'<a href="assets/img/brand/story-{n}.jpg" download="soul-meets-heide-story-{n}.jpg" data-story aria-label="Story-Bild {n} laden: {esc(d)}" data-en-aria-label="Download story image {n}: {esc(e)}">'
                    f'<img src="assets/img/brand/story-{n}-thumb.jpg" width="108" height="192" alt="" loading="lazy" decoding="async"></a>'
                    for n, d, e in ((1, "Logo über der Heide", "logo over the heath"), (2, "volle Tanzfläche um 22:12 Uhr", "the full dance floor at 22:12"), (3, "Neonschild „Let’s Dance!“", "neon sign “Let’s Dance!”")))
    return f'''<footer class="foot" data-theme="night">
  <div class="wrap">
    <div class="foot__top">
      <div class="foot__logobox"><img class="foot__logo" src="assets/img/brand/logo-primary.svg" width="1206" height="1058" alt="Soul meets Heide" loading="lazy" decoding="async">
        <p class="foot__logonote"{en("Our logo has been redrawn. On shirts, banners and in the film you still see the earlier one.")}>Unser Logo ist neu gezeichnet. Auf Shirts, Bannern und im Film siehst du noch das bisherige.</p></div>
      <div>
        <p class="display foot__say"{en("See you <em>next time.</em>")}>Bis zum <em>nächsten Mal.</em></p>
        <div class="foot__contact">
          <p{en("Questions about the night, tickets or getting there? Kerstin answers personally.")}>Fragen zum Abend, zu Tickets oder zur Anreise? Kerstin antwortet persönlich.</p>
          <p class="foot__reach">{phone}<a class="foot__mail" href="mailto:{MAIL}">{MAIL_WBR}</a></p>
          <div class="foot__social"><a class="btn btn--ghost btn--sm" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Facebook group")}>Facebook-Gruppe</span></a><a class="btn btn--ghost btn--sm" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a><a class="btn btn--ghost btn--sm" href="feed.xml">{I["rss"]}<span{en("RSS feed")}>RSS-Feed</span></a>{share}</div>
        </div>
      </div>
    </div>
    <div class="foot__story" id="story">
      <div><p class="foot__label"{en("For your story")}>Für deine Story</p><p{en(f"Three vertical pictures and a silent {CLIP_S}-second clip to save and post. Tag us: @soulmeetsheide")}>Drei Hochkant-Bilder und ein stummer {CLIP_S}-Sekunden-Clip zum Sichern und Posten. Markier uns: @soulmeetsheide</p></div>
      <div class="foot__storypics">{story}<a class="btn btn--ghost btn--sm" href="assets/video/hero-loop-p.mp4" download="soul-meets-heide-clip.mp4">{I["dl"]}<span{en(f"Clip · {CLIP_S} s")}>Clip · {CLIP_S} Sek.</span></a></div>
    </div>
    <div class="foot__bottom">
      <p>© 2026 Kerstin Schütte · Soul meets Heide<br><span{en("Photos 2025: Thomas Laukat · Pictures 2026: from the aftermovie of Vol. II")}>Fotos 2025: Thomas Laukat · Bilder 2026: aus dem Aftermovie von Vol. II</span></p>
      <p{en("No cookies, no tracking. Fonts, photos and film are served by this site; the ticket shop only loads when you ask for it.")}>Keine Cookies, kein Tracking. Schriften, Fotos und Film liegen auf dieser Seite; der Ticketshop lädt erst, wenn du es willst.</p>
      <nav aria-label="Rechtliches" data-en-aria-label="Legal"><a href="impressum.html"{en("Legal notice")}>Impressum</a><a href="datenschutz.html"{en("Privacy")}>Datenschutz</a>{calm}<a href="{home}#top"{en("Back to top ↑")}>Nach oben ↑</a></nav>
    </div>
  </div>
</footer>
'''


def alarm_dialog():
    mailto_de = f"mailto:{MAIL}?subject={q(SUBJ_DE)}&body={q(BODY_DE)}"
    mailto_en = f"mailto:{MAIL}?subject={q(SUBJ_EN)}&body={q(BODY_EN)}"
    gmail_de = f"https://mail.google.com/mail/?view=cm&fs=1&to={q(MAIL)}&su={q(SUBJ_DE)}&body={q(BODY_DE)}"
    gmail_en = f"https://mail.google.com/mail/?view=cm&fs=1&to={q(MAIL)}&su={q(SUBJ_EN)}&body={q(BODY_EN)}"
    outl_de = f"https://outlook.live.com/mail/0/deeplink/compose?to={q(MAIL)}&subject={q(SUBJ_DE)}&body={q(BODY_DE)}"
    outl_en = f"https://outlook.live.com/mail/0/deeplink/compose?to={q(MAIL)}&subject={q(SUBJ_EN)}&body={q(BODY_EN)}"
    text_de = f"Betreff: {SUBJ_DE}\n\n" + BODY_DE.replace("\r\n", "\n")
    text_en = f"Subject: {SUBJ_EN}\n\n" + BODY_EN.replace("\r\n", "\n")
    wa_no = re.sub(r"\D", "", str(ALERT.get("whatsapp") or ""))
    wa = ""
    if wa_no:
        wa_de = "https://wa.me/" + wa_no + "?text=" + q(BODY_DE.replace("\r\n", "\n"))
        wa_en = "https://wa.me/" + wa_no + "?text=" + q(BODY_EN.replace("\r\n", "\n"))
        wa = (f'<section class="way way--wa" aria-labelledby="way-wa"><h3 id="way-wa"{en("By WhatsApp")}>Per WhatsApp</h3>'
              f'<p{en("The message to Kerstin is already written. All you do is tap Send.")}>Die Nachricht an Kerstin ist schon geschrieben, du tippst nur auf Senden.</p>'
              f'<a class="btn btn--line way__btn" href="{wa_de}" data-en-href="{wa_en}" target="_blank" rel="noopener">{I["chat"]}<span{en("Write on WhatsApp")}>Per WhatsApp schreiben</span></a></section>')
    call = (f'<p><span{en("Rather call? Kerstin:")}>Lieber anrufen? Kerstin:</span> <a href="tel:{PHONE_TEL}"{en(PHONE)}>{PHONE_DE}</a></p>' if PHONE else "")
    doi = ALERT.get("doubleOptIn", True)
    fine_de = ("Du bekommst eine E-Mail, sobald Termin und Vorverkaufsstart feststehen. " + ("Vorher bestätigst du deine Adresse einmal über einen Link, den wir dir schicken. " if doi else "")
               + 'Deine Adresse wird für nichts anderes verwendet. <a href="datenschutz.html">Datenschutz</a>')
    ok_html = ((f'<b{en("Almost done.")}>Fast geschafft.</b> <span{en("Please confirm your address with the link in the email we are sending you now. After that you are on the list.")}>Bitte bestätige deine Adresse über den Link in der E-Mail, die wir dir jetzt schicken. Danach stehst du auf der Liste.</span>') if doi else
               (f'<b{en("You’re on the list.")}>Du stehst auf der Liste.</b> <span{en("You will get an email as soon as the date and ticket sales are set.")}>Du bekommst eine E-Mail, sobald Termin und Vorverkauf feststehen.</span>'))
    fine_en = ("You get one email as soon as the date and the start of ticket sales are set. " + ("Before that you confirm your address once, using a link we send you. " if doi else "")
               + 'Your address is used for nothing else. <a href="datenschutz.html">Privacy</a>')
    return f"""<dialog class="sheet" id="alarm" aria-labelledby="alarm-h">
  <div class="sheet__card">
    <div class="sheet__top"><p class="eyebrow"{en("Vol. III · date to be announced")}>Vol. III · Termin folgt</p><button class="x sheet__x" type="button" data-close aria-label="Schließen" data-en-aria-label="Close">✕</button></div>
    <h2 class="display sheet__h" id="alarm-h"{en("Be the first to know <em>when the date is set.</em>")}>Erfahre es, <em>sobald der Termin steht.</em></h2>

    <form class="sheet__form" data-alarm-form hidden novalidate>
      <label for="alarm-mail"{en("Your email address")}>Deine E-Mail-Adresse</label>
      <div class="sheet__row"><input id="alarm-mail" name="email" type="email" inputmode="email" autocomplete="email" required placeholder="name@beispiel.de"><button class="btn btn--ink" type="submit"><span{en("Notify me")}>Sag mir Bescheid</span></button></div>
      <label class="sheet__check"><input type="checkbox" name="future"><span{en("Let me know about later editions too")}>Auch bei späteren Ausgaben Bescheid geben</span></label>
      <p class="sheet__fine"{en(fine_en)}>{fine_de}</p>
      <p class="sheet__err" role="alert" hidden></p>
      <p class="sheet__ok2" hidden role="status">{ok_html} <span class="sheet__demo" hidden{en("(Preview: nothing was sent.)")}>(Vorschau: Es wurde nichts gesendet.)</span></p>
    </form>

    <div class="ways" data-alarm-ways>
      <section class="way way--mail" aria-labelledby="way-mail">
        <h3 id="way-mail"{en("By email")}>Per E-Mail</h3>
        <p{en("The message to Kerstin, your host, is already written. All you do is tap Send. She replies as soon as the date is set, and uses your address for nothing else.")}>Die Nachricht an Gastgeberin Kerstin ist schon geschrieben, du tippst nur auf Senden. Sie antwortet, sobald der Termin steht, und nutzt deine Adresse für nichts anderes.</p>
        <a class="btn btn--ink way__btn" href="{mailto_de}" data-en-href="{mailto_en}" data-alarm-sent>{I["mailto"]}<span{en("Send the email to Kerstin")}>E-Mail an Kerstin schicken</span></a>
        <p class="way__done" data-alarm-done hidden role="status"><b{en("Almost there.")}>Fast geschafft.</b> <span{en("Now just tap Send in your mail program. Afterwards you will find the message in your Sent folder. Nothing opened? Then “Other ways and help” below has the address and the text to copy.")}>Jetzt nur noch im Mailprogramm auf Senden tippen. Die Nachricht findest du danach im Ordner „Gesendet“. Es hat sich nichts geöffnet? Dann stehen unter „Andere Wege und Hilfe“ Adresse und Text zum Kopieren.</span></p>
      </section>
      {wa}
      <section class="way way--cal" aria-labelledby="way-cal">
        <h3 id="way-cal"{en("In your calendar")}>Im Kalender</h3>
        <p{en("No sign-up: the date and the start of ticket sales appear in your calendar by themselves. Your calendar will not send you a notification about it.")}>Ohne Anmeldung: Termin und Vorverkaufsstart erscheinen von selbst in deinem Kalender. Eine Benachrichtigung schickt der Kalender dabei nicht.</p>
        <a class="btn btn--line way__btn" href="{WEBCAL}" data-cal data-gcal="{GCAL}">{I["cal"]}<span{en("Add to my calendar")}>In meinen Kalender</span></a>
        <p class="way__note" data-cal-android hidden{en("On Android phones this opens Google Calendar in the browser. If the subscription does not work there, take the email route.")}>Auf Android-Handys öffnet sich Google Kalender im Browser. Klappt das Abo dort nicht, nimm den Weg per E-Mail.</p>
      </section>
    </div>

    <details class="way__more sheet__more">
      <summary{en("Other ways and help")}>Andere Wege und Hilfe</summary>
      <div class="sheet__help">
        <h4{en("You read your email in the browser?")}>Du liest deine E-Mails im Browser?</h4>
        <p><span{en("These two open the finished message directly:")}>Diese beiden öffnen die fertige Nachricht direkt:</span> <a href="{gmail_de}" data-en-href="{gmail_en}" target="_blank" rel="noopener" data-alarm-sent>Gmail</a> · <a href="{outl_de}" data-en-href="{outl_en}" target="_blank" rel="noopener" data-alarm-sent>Outlook.com</a>. <span{en("For Yahoo, iCloud and all other mailboxes: start a new email, then paste the address and the text.")}>Für GMX, WEB.DE, T-Online und alle anderen: neue E-Mail beginnen, dann Adresse und Text einfügen.</span></p>
        <p class="way__copy"><button class="btn btn--line btn--sm" type="button" data-copy="{MAIL}" data-copy-msg="Adresse kopiert." data-en-data-copy-msg="Address copied.">{I["copy"]}<span{en("Copy the address")}>Adresse kopieren</span></button><button class="btn btn--line btn--sm" type="button" data-copy="{esc(text_de)}" data-en-data-copy="{esc(text_en)}" data-copy-msg="Text kopiert – jetzt in die E-Mail einfügen." data-en-data-copy-msg="Text copied — now paste it into the email.">{I["copy"]}<span{en("Copy the text")}>Text kopieren</span></button></p>
        <h4{en("The calendar does not open?")}>Der Kalender öffnet sich nicht?</h4>
        <p><span{en("Then no calendar program on this device has picked up the link. In the browser:")}>Dann hat kein Kalenderprogramm auf diesem Gerät den Link übernommen. Im Browser:</span> <a href="{GCAL}" target="_blank" rel="noopener"{en("Open Google Calendar")}>Google Kalender öffnen</a>. <span{en("For Outlook, Thunderbird and others: copy the subscription address and add it in your calendar as an “internet calendar”.")}>Für Outlook, Thunderbird und andere: Abo-Adresse kopieren und im Kalender als „Internetkalender“ hinzufügen.</span></p>
        <p class="way__copy"><button class="btn btn--line btn--sm" type="button" data-copy="{SITE.get("url", "")}soul-meets-heide.ics" data-copy-msg="Abo-Adresse kopiert." data-en-data-copy-msg="Subscription address copied.">{I["copy"]}<span{en("Copy the subscription address")}>Abo-Adresse kopieren</span></button></p>
        <h4{en("Rather follow along or call?")}>Lieber mitlesen oder anrufen?</h4>
        <p><span{en("The date will also be announced here:")}>Der Termin steht dann auch hier:</span> <a href="{IG}" target="_blank" rel="noopener">Instagram</a> · <a href="{FB}" target="_blank" rel="noopener"{en("Facebook group")}>Facebook-Gruppe</a> · <a href="feed.xml"{en("RSS feed (for feed readers)")}>RSS-Feed (für Feed-Reader)</a></p>
        {call}
      </div>
    </details>
  </div>
</dialog>
"""


SAVE_BTN = (f'<button class="lb__save" type="button" data-lb-save>{I["dl"]}<span{en("Save this picture")}>Dieses Bild speichern</span></button>'
            if (EVENT.get("gallery") or {}).get("allowSave", True) else "")


def dialogs():
    return f'''<dialog class="cine" id="cine" aria-label="Aftermovie Vol. II" data-en-aria-label="Aftermovie Vol. II">
  <div class="cine__bar"><span>Soul meets Heide · Aftermovie Vol. II</span><span class="cine__tools"><button class="lb__tool" type="button" data-alarm data-show="tba" aria-label="Sag mir Bescheid" data-en-aria-label="Notify me">{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button><a class="lb__tool" href="#tickets" data-close data-show="onsale" aria-label="Tickets">{I["ticket"]}<span>Tickets</span></a><button class="lb__tool" type="button" data-share="film" aria-label="Film teilen" data-en-aria-label="Share the film">{I["share"]}<span{en("Share")}>Teilen</span></button><button class="x" type="button" data-close aria-label="Film schließen" data-en-aria-label="Close film">✕</button></span></div>
  <div class="cine__stage">
    <video controls playsinline preload="none" poster="assets/img/film/ball-1600.webp" data-xs="assets/video/film-480.mp4" data-sd="assets/video/film-720.mp4" data-hd="assets/video/film-1080.mp4">
      <track kind="subtitles" srclang="en" label="English" src="assets/video/film.en.vtt">
      <track kind="subtitles" srclang="de" label="Deutsch" src="assets/video/film.de.vtt">
    </video>
    <div class="cine__warn" hidden>
      <p{en("The film runs for 1:53, with sound and fast-changing lights.")}>Der Film dauert 1:53, läuft mit Ton und zeigt schnelle Lichtwechsel.</p>
      <button class="btn" type="button" data-film-play>{I["play"]}<span{en("Play the film")}>Film abspielen</span></button>
    </div>
    <p class="cine__hint"><span{en("Bigger? Turn your phone sideways, or:")}>Größer? Handy quer halten oder:</span><button class="lb__tool" type="button" data-film-full>{I["full"]}<span{en("Full screen")}>Vollbild</span></button></p>
  </div>
</dialog>
<dialog class="lb" id="lb" aria-label="Fotogalerie" data-en-aria-label="Photo gallery">
  <div class="lb__bar">
    <div class="lb__tabs" role="group" aria-label="Album"><button type="button" data-album="a" aria-pressed="true"{en("First night 2025")}>Premiere 2025</button><button type="button" data-album="b" aria-pressed="false">Vol. II 2026</button></div>
    <span class="lb__count num" aria-live="polite">1 / 32</span>
    <span class="lb__tools"><button class="lb__tool" type="button" data-lb-grid aria-pressed="false" aria-label="Übersicht aller Bilder" data-en-aria-label="Overview of all pictures">{I["grid"]}<span{en("All")}>Alle</span></button><button class="lb__tool" type="button" data-lb-share aria-label="Dieses Bild teilen" data-en-aria-label="Share this picture">{I["share"]}<span{en("Share")}>Teilen</span></button></span>
    <button class="x" type="button" data-close aria-label="Galerie schließen" data-en-aria-label="Close gallery">✕</button>
  </div>
  <div class="lb__stage"><img alt="" decoding="async"><button class="lb__nav lb__nav--p" type="button" aria-label="Vorheriges Bild" data-en-aria-label="Previous picture">‹</button><button class="lb__nav lb__nav--n" type="button" aria-label="Nächstes Bild" data-en-aria-label="Next picture">›</button></div>
  <div class="lb__grid" hidden></div>
  <div class="lb__foot"><p class="lb__cap"></p><p class="lb__meta"><span class="lb__credit"></span>{SAVE_BTN}</p><div class="lb__strip"></div></div>
</dialog>
{alarm_dialog()}
<p class="toast" role="status" aria-live="polite"></p>
<p class="preview-flag preview-flag--signup" hidden><span{en("Preview: this is how “Notify me” looks once a newsletter service is connected. Nothing is sent here.")}>Vorschau: So sieht „Sag mir Bescheid“ aus, sobald ein Newsletter-Dienst angeschlossen ist. Hier wird nichts gesendet.</span><a href="./"{en("Back")}>Zurück</a></p>
<p class="preview-flag" hidden><span{en("Preview: this is how the page looks during ticket sales (sample data from Vol. II).")}>Vorschau: So sieht die Seite im Vorverkauf aus (Beispieldaten von Vol. II).</span><a href="./"{en("Back")}>Zurück</a></p>
'''


# ------------------------------------------------------------------ Startseite
def page():
    k = IMG["kerstin"]
    cfg = {"event": {x: y for x, y in EVENT["event"].items() if not x.startswith("_")}, "preview": {x: y for x, y in EVENT["preview"].items() if not x.startswith("_")},
           "alert": {"endpoint": ALERT.get("endpoint"), "extraFields": ALERT.get("extraFields") or {}}, "history": {"vol2EarlyBird": EB}}
    preload = ('\n<link rel="preload" as="image" href="assets/img/film/hero-poster-l.webp" media="(min-aspect-ratio: 4/5)" type="image/webp">'
               '\n<link rel="preload" as="image" href="assets/img/film/hero-poster-p.webp" media="not all and (min-aspect-ratio: 4/5)" type="image/webp">')
    hud_scale = "".join(f'<span style="top:{i / 7 * 100:.2f}%">{(18 + i) % 24:02d}:00</span>' for i in range(8))
    venue_links = alink(MAPS, "In Google Maps öffnen", "Open in Google Maps")
    hotel_links = (f'<a class="link-arrow" href="tel:{HOTEL_TEL}">{ico("phone", 16)}<span{en("+49 4137 8090")}>{HOTEL_TEL_SHOW}</span></a>'
                   + f'<a class="link-arrow" href="mailto:{HOTEL_MAIL}">{ico("mailto", 16)}<span>{HOTEL_MAIL}</span></a>'
                   + alink(HOTEL_URL, "Website des Hotels", "Hotel website (English)", attrs=f' data-en-href="{HOTEL_URL_EN}" data-print="heide-hotel-reinstorf.de"') + alink(MAPS_HOTEL, "Google Maps", "Google Maps"))
    team_pics = "".join(f'<figure><button type="button" data-lb="b:{v}" aria-label="{esc("Bild vergrößern: " + CAP2[v][2])}" data-en-aria-label="{esc("Enlarge picture: " + CAP2[v][3])}">'
                        f'{img("vol2", v, "(min-width:860px) 30vw, 92vw", CAP2[v][2], CAP2[v][3])}</button><figcaption{en(CAP2[v][1])}>{CAP2[v][0]}</figcaption></figure>' for v in ("bar", "pan", "jacket"))
    glance_pics = "".join(f'<button type="button" data-lb="a:{v}" aria-label="{esc("Foto vergrößern: " + CAP[v][2])}" data-en-aria-label="{esc("Enlarge photo: " + CAP[v][3])}">'
                          f'{img("photos", v, "(min-width:900px) 17vw, 44vw", CAP[v][2], CAP[v][3])}<time>{tlabel(v)}</time></button>' for v in ("2115", "2207b", "2319", "0058b"))
    toc = "".join(f'<li><a href="{h}"><small>{i + 1:02d}</small><span{en(e)}>{d}</span></a></li>' for i, (h, d, e) in enumerate(MENU))
    stand_de, stand_en = dstr(datetime.date.today().isoformat())
    team_cfg = EVENT.get("team") or {}
    team_names = "".join(f'<li><b>{esc(m.get("role", ""))}</b><span>{esc(m.get("name", ""))}</span></li>' for m in team_cfg.get("members", []) if m.get("name"))
    film_row = f'<li><b{en("Aftermovie Vol. II")}>Aftermovie Vol. II</b><span>{esc(team_cfg["film"])}</span></li>' if team_cfg.get("film") else ""
    v1_djs = (" · ".join(f"<b>{esc(n)}</b>" for n in V1_DJS)) if V1_DJS else None
    tix_links = f'<a class="link-arrow" href="#kartenkauf"><span{en("How buying tickets works")}>So läuft der Kartenkauf</span>{ico("down", 16)}</a>'
    solo_links = alink(FB, "Zur Facebook-Gruppe", "To the Facebook group")
    phone_link = f'<a class="link-arrow" href="tel:{PHONE_TEL}">{ico("phone", 16)}<span{en(PHONE)}>{PHONE_DE}</span></a>' if PHONE else f'<a class="link-arrow" href="impressum.html"><span{en("Phone number: see legal notice")}>Telefonnummer: siehe Impressum</span>{ico("arrow", 16)}</a>'
    contact_links = phone_link + f'<a class="link-arrow" href="mailto:{MAIL}">{ico("mailto", 16)}<span>{MAIL_WBR}</span></a>'
    def faq(q_de, q_en, a_de, a_en):
        return f'<div class="is-open"><dt><button type="button" data-faq{en(q_en)}>{q_de}</button></dt><dd{en(a_en)}>{a_de}</dd></div>'
    def trow(key, de, en_, body, body_en):
        return (f'<details class="trv trv--{key}" data-trv open><summary><span{en(en_)}>{de}</span></summary>'
                f'<div class="trv__body"{en(body_en)}>{body}</div></details>')
    ext = ' target="_blank" rel="noopener"'
    travel_rows = (f'<p class="travel__intro"{en("The routes lead to Bardowick, the venue of 2026. The first night in 2025 was right outside Lüneburg too.")}>Die Wege führen nach Bardowick, dem Ort von 2026. Auch die Premiere 2025 lag direkt vor Lüneburg.</p>'
        '<div class="travel">'
        + trow("car", "Mit dem Auto", "By car",
               '<ul class="trv__list">'
               "<li><b>Fürs Navi:</b> Viti-Furth 2, 21357 Bardowick</li>"
               "<li><b>Aus Hamburg:</b> A 39, Abfahrt Handorf oder Lüneburg-Nord, je nach Verkehr rund 45 Minuten</li>"
               "<li><b>Aus Köln, dem Ruhrgebiet und Bremen:</b> A 1 bis zum Maschener Kreuz, dort beginnt die A 39</li>"
               "<li><b>Aus Hannover und dem Süden:</b> A 7 bis zum Maschener Kreuz, dann A 39</li>"
               "<li><b>Aus Flensburg, Kiel und Lübeck:</b> über Hamburg zum Maschener Kreuz, dann A 39</li>"
               "<li><b>Aus Uelzen und Braunschweig:</b> B 4</li>"
               "<li><b>Aus Berlin und Dresden:</b> A 24, dann über Lauenburg (B 209)</li>"
               "<li><b>Parken:</b> für Vol. III noch offen</li>"
               "</ul>",
               '<ul class="trv__list">'
               "<li><b>For your sat nav:</b> Viti-Furth 2, 21357 Bardowick</li>"
               "<li><b>From Hamburg:</b> A 39 motorway, exit Handorf or Lüneburg-Nord, about 45 minutes depending on traffic</li>"
               "<li><b>From Cologne, the Ruhr and Bremen:</b> A 1 to the Maschener Kreuz junction, where the A 39 begins</li>"
               "<li><b>From Hanover and the south:</b> A 7 to the Maschener Kreuz, then the A 39</li>"
               "<li><b>From Flensburg, Kiel and Lübeck:</b> via Hamburg to the Maschener Kreuz, then the A 39</li>"
               "<li><b>From Uelzen and Braunschweig:</b> B 4</li>"
               "<li><b>From Berlin and Dresden:</b> A 24, then via Lauenburg (B 209)</li>"
               "<li><b>Parking:</b> still open for Vol. III</li>"
               "</ul>")
        + trow("train", "Mit der Bahn", "By train",
               "Ziel ist der Bahnhof Lüneburg an der Strecke Hamburg–Hannover: ab Hamburg Hbf gut 30 Minuten mit dem Regionalexpress, ab Hannover Hbf rund eine Stunde mit dem ICE. Die Regionalbahn RB 31 hält auch in Bardowick, eine Station vor Lüneburg.",
               "Head for Lüneburg station on the Hamburg–Hanover line: a good 30 minutes from Hamburg Hauptbahnhof (the main station) by regional express, about an hour from Hanover by ICE. The regional train RB 31 also stops in Bardowick, one stop before Lüneburg.")
        + trow("plane", "Mit dem Flugzeug", "By plane",
               "Nächster Flughafen ist Hamburg (HAM). Von dort in drei Schritten: mit der S-Bahn S1 in rund 25 Minuten zum Hamburger Hauptbahnhof, weiter mit dem Regionalexpress in gut 30 Minuten nach Lüneburg, am Bahnhof ins Taxi. Zusammen rund anderthalb Stunden bis Lüneburg.",
               f'The nearest airport is Hamburg (HAM). From there it takes three steps: the S-Bahn (suburban train) line S1 to Hamburg Hauptbahnhof, the main station, in about 25 minutes; a regional express to Lüneburg in a good 30 minutes; then a taxi from the station. About an hour and a half to Lüneburg in all. Train times in English: <a href="{BAHN_EN}" target="_blank" rel="noopener">int.bahn.de</a>.')
        + trow("hotel", "Zum Heide Hotel", "To the Heide Hotel",
               f'Fürs Navi: Alte Schulstraße 6, 21400 Reinstorf. Vom Bahnhof Lüneburg sind es gut zehn Kilometer – am einfachsten mit dem Taxi. 2026 startete am Hotel der Shuttle zur Party. <a href="{TAXI}"{ext}>Taxi in Lüneburg suchen (Google Maps)</a>',
               f'For your sat nav: Alte Schulstraße 6, 21400 Reinstorf. From Lüneburg station it is a good ten kilometres (six miles), easiest by taxi. In 2026 the shuttle to the party left from the hotel. <a href="{TAXI}" target="_blank" rel="noopener">Find a taxi in Lüneburg (Google Maps)</a>')
        + trow("other", "Ohne Zimmer im Heide Hotel", "Not staying at the Heide Hotel",
               f'Lüneburg mit vielen Hotels liegt 6 km von der Event-Fabrik: mit dem Taxi oder mit der RB 31 eine Station bis Bardowick. Den Weg vom Bahnhof Bardowick zur Event-Fabrik zeigt <a href="{MAPS}"{ext}>Google Maps</a>.',
               f'Lüneburg, with plenty of hotels, is 6 km (4 miles) from the Event-Fabrik: by taxi, or one stop on the RB 31 to Bardowick. <a href="{MAPS}" target="_blank" rel="noopener">Google Maps</a> shows the way from Bardowick station to the Event-Fabrik.')
        + trow("night", "Nachts zurück", "Back at night",
               f'2026 fuhr der Shuttle um 2 Uhr zurück zum Heide Hotel. Wer früher gehen oder nach Lüneburg oder Hamburg möchte, bestellt am besten ein <a href="{TAXI}"{ext}>Taxi</a> vor oder fragt in der <a href="{FB}"{ext}>Facebook-Gruppe</a> nach einer Mitfahrgelegenheit. Zugverbindungen in der Nacht zeigt <a href="{BAHN}"{ext}>bahn.de</a>.',
               f'In 2026 the shuttle went back to the Heide Hotel at 2 am. If you want to leave earlier, or are heading to Lüneburg or Hamburg, book a <a href="{TAXI}" target="_blank" rel="noopener">taxi</a> in advance or ask for a lift in the <a href="{FB}" target="_blank" rel="noopener">Facebook group</a>. For night trains, check <a href="{BAHN_EN}" target="_blank" rel="noopener">int.bahn.de</a>.')
        + trow("after", "Der Tag danach", "The day after",
               f'Lüneburg liegt sechs Kilometer von Bardowick: eine alte Hansestadt mit Backsteingiebeln, dem Platz Am Sande und vielen Cafés. Gut für ein spätes Frühstück, bevor es nach Hause geht. <a href="{LUENEBURG}"{ext}>lueneburg.info</a>',
               f'Lüneburg is six kilometres (four miles) from Bardowick: an old Hanseatic town with brick gables, the square called Am Sande and plenty of cafés. Good for a late breakfast before you head home. <a href="{LUENEBURG}" target="_blank" rel="noopener">lueneburg.info</a>')
        + "</div>")
    times = ('<ol class="times">'
             f'<li><time>19:16</time><span{en("Guests are arriving")}>Gäste kommen an</span></li>'
             f'<li><time>20:55</time><span{en("A circle opens on the dance floor")}>Auf der Tanzfläche geht ein Kreis auf</span></li>'
             f'<li><time>23:02</time><span{en(f"{DT} is on stage")}>{DT} steht auf der Bühne</span></li>'
             f'<li><time>00:57</time><span{en("Still dancing")}>Es wird noch getanzt</span></li>'
             '</ol>'
             f'<p class="times__note"{en("The times of four photos from the first night in Embsen.")}>Die Uhrzeiten von vier Fotos der Premiere in Embsen.</p>')
    open_items = [("Termin", "Date"), ("Ort", "Venue"), ("Line-up", "Line-up"), ("Hotel &amp; Shuttle", "Hotel &amp; shuttle"), ("Einlass, Beginn, Ende", "Doors, start, finish"), ("Parken", "Parking"),
                  ("Preise", "Prices"), ("Karte oder bar", "Card or cash"), ("Garderobe", "Cloakroom"), ("Stufen &amp; Sitzplätze", "Steps &amp; seating")]
    open_list = "".join(f"<li{en(e)}>{d}</li>" for d, e in open_items)
    help_line = (f'<a href="tel:{PHONE_TEL}"{en(PHONE)}>{PHONE_DE}</a> · ' if PHONE else "") + f'<a href="mailto:{MAIL}">{MAIL_WBR}</a>'
    film_btn_label = 'aria-label="Film abspielen, 1 Minute 53, mit Ton" data-en-aria-label="Play the film, 1 minute 53, with sound"'
    S = [head_html("Soul meets Heide – Lüneburgs Soul Night", "Soul meets Heide – Lüneburg’s Soul Night",
                   f"Soul, Funk & Disco am Rand der Lüneburger Heide. Einmal im Jahr. Live-Acts wie {DT} und The British Collective, DJs der Soul-Szene – und eine Nacht, die bleibt.",
                   f"Soul, funk & disco on the edge of the Lüneburg Heath, near Hamburg. Once a year. Live acts like {DT} and The British Collective, DJs from the soul scene — and a night that stays with you.",
                   extra_head=preload)]
    A = S.append
    A('<canvas class="flecks" aria-hidden="true"></canvas>\n')
    A(header_html())
    A(f'''
<main id="inhalt">
<p class="print-only"{en("Soul meets Heide · " + SITE["url"].replace("https://", "").rstrip("/") + " · as of " + stand_en)}>Soul meets Heide · {SITE["url"].replace("https://", "").rstrip("/")} · Stand: {stand_de}</p>
<!-- ============ HERO: Dämmerung über der Heide ============ -->
<section class="hero" id="top" data-theme="night" aria-label="Soul meets Heide">
  <div class="hero__stage">
    <div class="hero__sky"></div>
    <div class="hero__stars" aria-hidden="true">{stars()}</div>
    <div class="hero__glow"></div>
    {rays_svg()}
    <div class="hero__portal">
      <picture><source media="not all and (min-aspect-ratio: 4/5)" srcset="assets/img/film/hero-poster-p.webp" width="720" height="1280"><img src="assets/img/film/hero-poster-l.webp" width="1600" height="900" alt="" decoding="async" fetchpriority="high"></picture>
      <video muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" data-land="assets/video/hero-loop-l.mp4" data-port="assets/video/hero-loop-p.mp4"></video>
    </div>
    <div class="hero__record">{record_svg()}</div>
    <div class="hero__hills">{HILLS}<div class="ground"></div></div>

    <div class="hero__content">
      <h1 class="hero__title"><span class="sr-only">Soul meets Heide</span>{hero_word()}</h1>
      <p class="hero__sub"{en('<b>Lüneburg’s Soul Night.</b> <span class="more">Soul, funk &amp; disco on the edge of the heath near Hamburg, Germany — once a year.</span>')}><b>Lüneburgs Soul Night.</b> <span class="more">Soul, Funk &amp; Disco am Rand der Heide – einmal im Jahr.</span></p>
      <p class="hero__live" data-show="tba"{en(f'Live so far: <b>{DT}</b> · <b>The British Collective</b><span class="feat"> with Omar, Junior &amp; Don{NB}E</span>')}>Live bisher: <b>{DT}</b> · <b>The British Collective</b><span class="feat"> mit Omar, Junior &amp; Don{NB}E</span></p>
      <p class="hero__live" data-show="onsale soldout">Live: <b data-bind="live-full"></b></p>
      <div class="hero__row">
        <a class="hero__status" href="#ueberblick" data-show="tba" aria-label="Vol. III: Termin folgt. Zum Überblick" data-en-aria-label="Vol. III: date to be announced. Go to the overview"><span class="dot"></span><span{en("Vol. III · date to be announced")}>Vol. III · Termin folgt</span>{ico("down", 15)}</a>
        <a class="hero__status" href="#ueberblick" data-show="onsale soldout"><span class="dot"></span><span><span data-bind="edition"></span> · <span data-bind="date-short"></span> · <span data-bind="venue"></span></span>{ico("down", 15)}</a>
        <button class="hero__calm hero__calm--inline" type="button" data-calm-toggle aria-pressed="false">{CALM_ICONS}{CALM_WORDS}</button>
      </div>
      <div class="hero__ctas">
        <a class="btn" href="#tickets" data-show="onsale">{I["ticket"]}<span data-bind="tix-cta">Tickets sichern</span></a>
        <button class="btn" type="button" data-film data-show="tba soldout">{I["play"]}<span{en('Watch the film<span class="opt"> · 1:53</span>')}>Film ansehen<span class="opt"> · 1:53</span></span></button>
        <button class="btn btn--ghost" type="button" data-film data-show="onsale">{I["play"]}<span{en("Watch the film")}>Film ansehen</span></button>
        <button class="btn btn--ghost" type="button" data-alarm data-show="tba">{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button>
      </div>
    </div>
    <button class="hero__calm hero__calm--corner" type="button" data-calm-toggle aria-pressed="false" aria-label="Bewegung anhalten oder einschalten" data-en-aria-label="Pause or resume motion">{CALM_ICONS}{CALM_WORDS}</button>

    <div class="film" aria-hidden="true" inert>
      <div class="film__inner">
        <p class="eyebrow"{en("Aftermovie · Vol. II")}>Aftermovie · Vol. II</p>
        <h2 class="display film__title"{en("The film.")}>Der Film.</h2>
        <button class="film__play" type="button" data-film {film_btn_label}>{I["play"]}</button>
        <p class="film__meta"><span{en("1:53 · with sound · English subtitles · flashing lights")}>1:53 · mit Ton · schnelle Lichtwechsel</span><span class="film__mb"{en(f" · {FILM_MB} MB")}> · {FILM_MB} MB</span></p>
        <p class="film__links"><button class="link-arrow film__share" type="button" data-share="film">{ico("share", 16)}<span{en("Send the film to friends")}>Film an Freunde schicken</span></button></p>
      </div>
      <blockquote class="film__quote"><span lang="en">“Soul is about togetherness, it’s about love.”</span><span class="q__tr" lang="de">„Bei Soul geht es um Zusammenhalt, um Liebe.“</span><cite>The British Collective</cite></blockquote>
    </div>
  </div>
  <span class="anchor-film" id="film"></span>
</section>

<!-- Film ohne Scroll-Animation (ruhige Ansicht und ohne JavaScript) -->
<section class="filmstatic" data-theme="night" aria-labelledby="h-filmstatic">
  {img("film", "ball", "100vw", "", "")}
  <div class="film__inner">
    <p class="eyebrow"{en("Aftermovie · Vol. II")}>Aftermovie · Vol. II</p>
    <h2 class="display film__title" id="h-filmstatic"{en("The film.")}>Der Film.</h2>
    <button class="film__play" type="button" data-film {film_btn_label}>{I["play"]}</button>
    <p class="film__meta"><span{en("1:53 · with sound · English subtitles · flashing lights")}>1:53 · mit Ton · schnelle Lichtwechsel</span><span class="film__mb"{en(f" · {FILM_MB} MB")}> · {FILM_MB} MB</span></p>
  </div>
</section>

<!-- ============ AUF EINEN BLICK ============ -->
<section class="glance" id="ueberblick" data-theme="night" aria-labelledby="h-glance">
  <div class="wrap glance__grid">
    <div class="glance__now">
      <p class="eyebrow reveal"><span{en("At a glance")}>Auf einen Blick</span> <span class="stand"{en("as of " + stand_en)}>Stand: {stand_de}</span></p>
      <h2 class="display glance__h reveal" id="h-glance" data-show="tba"{en("Vol. III: <em>date to be announced.</em>")}>Vol. III: <em>Termin folgt.</em></h2>
      <h2 class="display glance__h reveal" data-show="onsale soldout"><span data-bind="edition"></span>: <em data-bind="date-long"></em></h2>
      <p class="glance__p reveal" data-show="tba"{en("The third night is in the making. So far it has always been October: Friday 3 October 2025 and Saturday 17 October 2026. “And here’s to next time: Soul meets Heide 3!” says Kerstin at the end of the film.")}>Die dritte Nacht ist in Arbeit. Bisher war es immer im Oktober: am Freitag, 3. Oktober 2025, und am Samstag, 17. Oktober 2026. „Und fürs nächste Mal: Soul meets Heide 3!“, sagt Kerstin am Ende des Films.</p>
      <p class="glance__p reveal" data-show="onsale soldout"><span data-bind="venue"></span>, <span data-bind="city"></span>. <span data-show="onsale"{en("Tickets are on sale now — advance sale only.")}>Der Vorverkauf läuft – Tickets gibt es nur vorab.</span></p>
      <div class="glance__pics reveal" aria-label="Fotos der Premiere 2025" data-en-aria-label="Photos of the first night, 2025"><p class="glance__picslabel"{en("Photos of the first night, 2025")}>Fotos der Premiere 2025</p>{glance_pics}</div>
      <div class="glance__btns reveal">
        <button class="btn" type="button" data-alarm data-show="tba">{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button>
        <a class="btn" href="#tickets" data-show="onsale">{I["ticket"]}<span{en("Get tickets")}>Tickets sichern</span></a>
        <a class="btn btn--ghost" href="#anreise">{I["down"]}<span{en("Travel, hotel &amp; shuttle")}>Anreise, Hotel &amp; Bus</span></a>
        <button class="btn btn--ghost" type="button" data-share="infos">{I["share"]}<span{en("Send to friends")}>An Freunde schicken</span></button>
      </div>
    </div>
    <dl class="glance__facts reveal">
      <div><dt{en("What")}>Was</dt><dd{en("A night for dancing: DJs open the floor, the live act comes on late in the evening. Soul, funk and disco.")}>Eine Nacht zum Tanzen: DJs eröffnen die Tanzfläche, der Live-Act kommt am späten Abend. Soul, Funk und Disco.</dd></div>
      <div data-show="tba"><dt{en("Live so far")}>Live bisher</dt><dd><b>{DT}</b> (2025) · <b>The British Collective</b> feat. Omar, Junior, Don{NB}E (2026)</dd></div>
      <div data-show="onsale soldout"><dt>Live</dt><dd><b data-bind="live-full"></b></dd></div>
      <div data-show="tba"><dt{en("Where")}>Wo</dt><dd{en("Most recently: Event-Fabrik Bardowick, on Lüneburg’s doorstep. About 45 km (28 miles) south-east of Hamburg; the ICE train from Hanover to Lüneburg takes about an hour.")}>Zuletzt: Event-Fabrik Bardowick, direkt vor Lüneburg. Rund 45 km südöstlich von Hamburg; nach Lüneburg fährt der ICE ab Hannover rund eine Stunde.</dd></div>
      <div data-show="onsale soldout"><dt{en("Where")}>Wo</dt><dd><span data-bind="venue"></span>, <span data-bind="city"></span></dd></div>
      <div data-show="tba"><dt>Tickets</dt><dd{en("Advance sale only, via Eventim Light; sales for Vol. III have not started yet." + PRICE_EN)}>Nur im Vorverkauf über Eventim Light; für Vol. III läuft er noch nicht.{PRICE_DE}</dd></div>
      <div data-show="onsale soldout"><dt>Tickets</dt><dd><b class="glance__price" data-bind="price"></b><span{en("Advance sale only, via Eventim Light.")}>Nur im Vorverkauf über Eventim Light.</span></dd></div>
      <div data-show="onsale soldout" data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div>
      <div><dt{en("Hotel &amp; shuttle")}>Hotel &amp; Bus</dt><dd{en("In 2026: Heide Hotel Reinstorf, booked with the keyword “Soul meets Heide”, with a shuttle bus there and back (out at 8 pm, back at 2 am, €10 per person). Still open for Vol. III.")}>2026: Heide Hotel Reinstorf, Stichwort „Soul meets Heide“, mit Bus-Shuttle hin und zurück (20 Uhr hin, 2 Uhr zurück, 10 € pro Person). Für Vol. III noch offen.</dd></div>
      <div data-show="tba"><dt{en("To be confirmed")}>Noch offen</dt><dd{en("For Vol. III: date, venue, line-up, hotel and shuttle, doors, start and finish times, parking, prices, card or cash, cloakroom, steps and seating. All of that will be here as soon as the date is set.")}>Für Vol. III: Termin, Ort, Line-up, Hotel und Shuttle, Einlass, Beginn und Ende, Parken, Preise, Karten- oder Barzahlung, Garderobe, Stufen und Sitzplätze. Das alles steht hier, sobald der Termin da ist.</dd></div>
      <div><dt{en("Contact")}>Kontakt</dt><dd><span{en("Kerstin answers personally:")}>Kerstin antwortet persönlich:</span> {help_line}</dd></div>
    </dl>
  </div>
  <nav class="wrap toc reveal" aria-label="Auf dieser Seite" data-en-aria-label="On this page">
    <p class="toc__label"{en("On this page")}>Auf dieser Seite</p>
    <ol>{toc}<li class="toc__x"><button class="btn btn--ghost btn--sm toc__print" type="button" data-print>{I["print"]}<span{en("Print the essentials")}>Das Wichtigste drucken</span></button></li></ol>
  </nav>
</section>

<!-- ============ WAS DICH ERWARTET ============ -->
<section class="expect" id="erwartet" data-theme="night" aria-labelledby="h-expect">
  <div class="wrap">
    <div class="expect__grid">
      <div class="expect__text">
        <p class="eyebrow reveal"{en("What to expect")}>Was dich erwartet</p>
        <figure class="expect__punch reveal">
          <blockquote class="display manifest__punch" id="h-expect"><span{en("“It doesn’t get more soul than this.")}>„Mehr Soul geht nicht.</span><span class="b"{en("And all of it on the heath.”")}>Und das in der Heide.“</span></blockquote>
          <figcaption class="manifest__cite"{en("A voice from the 2026 aftermovie")}>Eine Stimme aus dem Aftermovie 2026</figcaption>
        </figure>
        <p class="lede reveal"{en(f"A night for dancing: DJs play soul, funk and disco, and late in the evening the live act takes the stage — {DT} in 2025, The British Collective in 2026. In between: dancing, a toast, seeing people again. And “Heide” is German for heath: Lüneburg sits on the edge of the Lüneburg Heath.")}>Eine Nacht zum Tanzen: DJs legen Soul, Funk und Disco auf, am späten Abend steht der Live-Act auf der Bühne – 2025 {DT}, 2026 The British Collective. Dazwischen: tanzen, anstoßen, Leute wiedersehen.</p>
      </div>
      <figure class="expect__pic reveal">
        <button type="button" data-lb="a:2207" aria-label="{esc("Foto vergrößern: " + CAP["2207"][2])}" data-en-aria-label="{esc("Enlarge photo: " + CAP["2207"][3])}">{img("photos", "2207", "(min-width:900px) 40vw, 92vw", CAP["2207"][2], CAP["2207"][3])}</button>
        <figcaption><time>22:07</time><span{en(CAP["2207"][1])}>{CAP["2207"][0]}</span></figcaption>
      </figure>
      <dl class="faq reveal">
        {faq("Party oder Konzert?", "Party or concert?", "Beides: eine Nacht zum Tanzen mit einem Live-Auftritt am späten Abend. Kein Sitzkonzert.", "Both: a night for dancing with a live show late in the evening. Not a seated concert.")}
        {faq("Wer kommt?", "Who comes?", "Stammgäste der Soul-Szene und Leute, die zum ersten Mal dabei sind – bei der Premiere 2025 waren das alle. „Menschen unterschiedlichen Alters, unterschiedlicher Nationalitäten kommen genau hier zusammen“, sagt eine Stimme im Film. Wie weit manche dafür fahren, steht weiter unten: von Flensburg bis Südafrika.", "Regulars of the soul scene and people who are there for the first time; at the first night in 2025 everybody was. “People of different ages and different nationalities come together right here,” says a voice in the film. How far some of them travel is listed further down: from Flensburg to South Africa.")}
        {faq("Muss ich mich auskennen?", "Do I need to know the scene?", "Nein. Soul, Funk und Disco, das ist die Welt von Stevie Wonder, Chaka Khan oder Earth, Wind &amp; Fire. Wer dazu gern tanzt, ist hier richtig.", "No. Soul, funk and disco is the world of Stevie Wonder, Chaka Khan or Earth, Wind &amp; Fire. If that makes you want to dance, you are in the right place.")}
        {faq("Was ziehe ich an?", "What do I wear?", "Worin du tanzen kannst. Auf den Fotos ist von Glitzer-Sneakern bis Hut und Mantel alles dabei.", "Whatever you can dance in. The photos show everything from sparkling sneakers to hat and coat.")}
        {faq("Allein kommen?", "Coming on your own?", f'Geht gut. Anschluss findest du schon vorher in der <a href="{FB}" target="_blank" rel="noopener">Facebook-Gruppe</a> oder auf <a href="{IG}" target="_blank" rel="noopener">Instagram</a> – oder du <a href="mailto:{MAIL}">schreibst Kerstin</a>.', f'Works well. You can say hello beforehand in the <a href="{FB}" target="_blank" rel="noopener">Facebook group</a> or on <a href="{IG}" target="_blank" rel="noopener">Instagram</a>, or simply <a href="mailto:{MAIL}">write to Kerstin</a>.')}
        {faq("Wird fotografiert?", "Are photos taken?", f'Ja, an den Abenden wird fotografiert und gefilmt; eine Auswahl siehst du hier. Wer nicht aufs Bild möchte, sagt es am Abend einfach dem Fotografen. Und wenn du hier auf einem Bild zu sehen bist und das nicht möchtest, <a href="mailto:{MAIL}">schreib Kerstin</a> – dann nehmen wir es herunter.', f'Yes, photos and film are taken on these nights; you can see a selection here. If you would rather not be photographed, tell the photographer on the night. If you appear in a picture here and would rather not, <a href="mailto:{MAIL}">write to Kerstin</a> and we will take it down.')}
      </dl>
    </div>
  </div>
</section>

<!-- ============ LINE-UP ============ -->
<section class="lineup" id="lineup" data-theme="night" aria-labelledby="h-lineup">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow reveal" data-show="tba"{en("Line-up · the story so far")}>Line-up · bisher erschienen</p>
      <p class="eyebrow reveal" data-show="onsale soldout">Line-up</p>
      <h2 class="display h2 reveal" id="h-lineup" data-show="tba"{en("Who has played here.")}>Wer hier schon gespielt hat.</h2>
      <h2 class="display h2 reveal" data-show="onsale soldout"{en("Who’s playing — <em>and who came before.</em>")}>Wer spielt – <em>und wer schon hier war.</em></h2>
      <p class="lede reveal" data-show="tba"{en("Two nights are behind us, each filed like a record. The third is in the making.")}>Zwei Nächte liegen hinter uns, jede einsortiert wie eine Platte. Die dritte ist in Arbeit.</p>
      <p class="lineup__hint reveal"{en("Fancy a listen? The song titles take you to YouTube, the mixes to Mixcloud.")}>Lust reinzuhören? Die Songtitel führen zu YouTube, die Mixe zu Mixcloud.</p>
    </header>
    <div class="eds">
      <article class="ed reveal">
        <div class="sleeve"><div class="sleeve__art"><div class="sleeve__disc" style="--lab:#2B3FE0"></div>
          <div class="sleeve__cover" style="--pos:30% 50%">{img("photos", "2309", "(min-width:760px) 340px, 78vw", f"{DT} mit Mikrofon vor blauem Vorhang", f"{DT} with a microphone in front of a blue curtain")}
            <p class="sleeve__cat"><span>SMH-001</span><span>2025</span></p>
            <p class="sleeve__title"><small{en("Vol. I · the first night")}>Vol. I · Die Premiere</small>{DT}</p>
          </div><span class="sticker"{en("Sold out")}>Ausverkauft</span></div></div>
        <div class="ed__body">
          <p class="ed__cat"{en("SMH-001 · 3 October 2025 · Embsen near Lüneburg")}>SMH-001 · 3. Oktober 2025 · Embsen bei Lüneburg</p>
          <h3 class="ed__act">{DT}</h3>
          <p class="ed__bio"{en(f"James “{DT}” Williams from Brooklyn is the voice of {DT}, the duo with Hubert Eaves III that released its boogie classics on Prelude Records in the early eighties. On the first night he was on stage at 23:02 and still signing autographs after midnight.")}>James „{DT}“ Williams aus Brooklyn ist die Stimme von {DT}, dem Duo mit Hubert Eaves III, das Anfang der Achtziger auf Prelude Records seine Boogie-Klassiker veröffentlichte. Bei der Premiere stand er um 23:02 Uhr auf der Bühne und schrieb nach Mitternacht noch Autogramme.</p>
          <dl class="ed__dl">
            <div><dt{en("Records")}>Platten</dt><dd>{yt("D-Train You're the One for Me", "You’re the One for Me")} (1981) · {yt("D-Train Keep On", "Keep On")} (1982) · {yt("D-Train Music 1983", "Music")} (1983)</dd></div>
            <div><dt>DJs</dt><dd{"" if v1_djs else en("Hand-picked DJs from the German soul scene")}>{v1_djs or "Ausgewählte DJs der deutschen Soul-Szene"}</dd></div>
            <div><dt{en("Guests")}>Gäste</dt><dd{en("From Flensburg to Garmisch, from London, Manchester and South Africa")}>Von Flensburg bis Garmisch, aus London, Manchester und Südafrika</dd></div>
          </dl>
          <div class="ed__links"><a class="link-arrow" href="#nacht"><span{en("The night in photos")}>Die Nacht in Fotos</span>{ico("arrow")}</a></div>
        </div>
      </article>
      <article class="ed reveal">
        <div class="sleeve"><div class="sleeve__art"><div class="sleeve__disc" style="--lab:#FD0D91"></div>
          <div class="sleeve__cover" style="--pos:69% 50%">{img("vol2", "trio", "(min-width:760px) 340px, 78vw", "The British Collective zu dritt auf der Bühne", "The British Collective, three singers on stage")}
            <p class="sleeve__cat"><span>SMH-002</span><span>2026</span></p>
            <p class="sleeve__title"><small>Vol. II · Back to Disco</small>The British Collective</p>
          </div></div></div>
        <div class="ed__body">
          <p class="ed__cat"{en("SMH-002 · 17 October 2026 · Event-Fabrik Bardowick")}>SMH-002 · 17. Oktober 2026 · Event-Fabrik Bardowick</p>
          <h3 class="ed__act">The British Collective</h3>
          <p class="ed__bio"{en(f"British soul united: in Bardowick, Omar, Junior Giscombe and Don{NB}E were on stage. The singer Noel McKoy, who died in November 2022, was part of The British Collective too.")}>Britischer Soul im Verbund: In Bardowick standen Omar, Junior Giscombe und Don{NB}E auf der Bühne. Zu The British Collective gehörte auch der Sänger Noel McKoy, der im November 2022 gestorben ist.</p>
          <ul class="ed__people">
            <li><b>Omar</b><span{en("Singer and multi-instrumentalist from London, a fixture of British soul ever since this song:")}>Sänger und Multiinstrumentalist aus London, seit diesem Lied eine feste Größe des britischen Soul:</span><i>{yt("Omar There's Nothing Like This", "There’s Nothing Like This")} (1990)</i></li>
            <li><b>Junior</b><span{en("Junior Giscombe from London. This song took him to number 2 in the US R&amp;B charts:")}>Junior Giscombe aus London. Mit diesem Lied kam er bis auf Platz 2 der R&amp;B-Charts in den USA:</span><i>{yt("Junior Mama Used to Say", "Mama Used to Say")} (1981)</i></li>
            <li><b>Don{NB}E</b><span{en("Singer, multi-instrumentalist and producer from Brixton. His best-known song:")}>Sänger, Multiinstrumentalist und Produzent aus Brixton. Sein bekanntestes Lied:</span><i>{yt("Don-E Love Makes the World Go Round", "Love Makes the World Go Round")} (1992)</i></li>
          </ul>
          <p class="ed__sub"{en("At the decks")}>An den Decks</p>
          <ul class="ed__people ed__people--djs">
            <li><b>Akim B</b><span{en("Absolut Soul · Germany")}>Absolut Soul · Deutschland</span></li>
            <li><b>Jon Jules</b><span{en("Mi-Soul Radio · United Kingdom")}>Mi-Soul Radio · Großbritannien</span><i><a class="listen" href="https://www.mixcloud.com/jonjules7/" target="_blank" rel="noopener"{en("His mixes on Mixcloud")}>Seine Mixe auf Mixcloud</a> · <a class="listen" href="https://mi-soul.com/jon-jules/" target="_blank" rel="noopener"{en("Jon Jules at Mi-Soul")}>Jon Jules bei Mi-Soul</a></i></li>
            <li><b>Captain Funk</b><span{en("France")}>Frankreich</span></li>
          </ul>
          <div class="ed__links"><button class="link-arrow" type="button" data-film><span{en("Watch the film · 1:53")}>Den Film ansehen · 1:53</span>{ico("arrow")}</button><a class="link-arrow" href="#vol2"><span{en("The night in pictures")}>Die Nacht in Bildern</span>{ico("arrow")}</a></div>
        </div>
      </article>
      <article class="ed ed--next reveal">
        <div class="sleeve sleeve--white" data-next-sleeve><div class="sleeve__art"><div class="sleeve__disc" style="--lab:#FDD174"></div>
          <div class="sleeve__cover"><img data-bind-cover hidden alt="" decoding="async"><span class="sleeve__hole"></span>
            <p class="sleeve__cat"><span data-bind="cat">SMH-003</span><span data-show="tba"{en("in the making")}>in Arbeit</span><span data-show="onsale soldout" data-bind="date-short"></span></p>
            <p class="sleeve__title" data-show="tba"><small>Vol. III</small><span{en("To be continued.")}>Fortsetzung folgt.</span></p>
            <p class="sleeve__title" data-show="onsale soldout"><small><span data-bind="edition"></span><span data-bind="motto-dot"></span></small><span data-bind="live"></span></p>
          </div></div></div>
        <div class="ed__body" data-show="tba">
          <p class="ed__cat"{en("SMH-003 · date to be announced")}>SMH-003 · Termin folgt</p>
          <h3 class="ed__act"{en("Line-up to follow.")}>Line-up folgt.</h3>
          <p class="ed__bio"{en("Who will be on stage is announced together with the date — here, in the group and on Instagram.")}>Wer auf der Bühne steht, verraten wir zusammen mit dem Termin – hier, in der Gruppe und auf Instagram.</p>
          <div class="ed__links"><button class="btn btn--sm" type="button" data-alarm>{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button></div>
        </div>
        <div class="ed__body" data-show="onsale soldout">
          <p class="ed__cat"><span data-bind="cat"></span> · <span data-bind="date-long"></span> · <span data-bind="venue"></span></p>
          <h3 class="ed__act" data-bind="live"></h3>
          <p class="ed__bio" data-bind="about"></p>
          <p class="ed__listen" data-bind-listen></p>
          <dl class="ed__dl"><div data-row><dt>DJs</dt><dd data-bind="djs"></dd></div><div data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div><div data-row><dt>Tickets</dt><dd data-bind="price"></dd></div></dl>
          <div class="ed__links"><a class="btn btn--sm" href="#tickets" data-show="onsale">{I["ticket"]}<span{en("Get tickets")}>Tickets sichern</span></a></div>
        </div>
      </article>
    </div>
  </div>
</section>

<!-- ============ DIE NACHT (Premiere 2025) ============ -->
<section class="night" id="nacht" data-theme="night" aria-labelledby="h-nacht">
  <div class="night__amb" aria-hidden="true"></div>
  <div class="wrap">
    <header class="night__head">
      <p class="eyebrow reveal"{en("The first night · 3 October 2025")}>Die Premiere · 3. Oktober 2025</p>
      <h2 class="display h2 reveal" id="h-nacht"{en("One night, <em>minute by minute.</em>")}>Eine Nacht, <em>Minute für Minute.</em></h2>
      <p class="lede reveal"{en("Scroll through the evening. Every photo carries the time it was taken.")}>Scroll durch den Abend. Bei jedem Foto steht, wann es entstand.</p>
      <p class="night__jump reveal"><button class="link-arrow" type="button" data-lb="a:1816" data-lb-grid-open>{ico("grid")}<span{en("All 32 photos at a glance")}>Alle 32 Fotos auf einen Blick</span></button><a class="link-arrow" href="#vol2"><span{en("On to the pictures of 2026")}>Weiter zu den Bildern 2026</span>{ico("down")}</a></p>
    </header>
    <div class="night__layout">
      <aside class="hud" aria-hidden="true">
        <div class="hud__clock"><span class="hud__h">18</span><span class="colon">:</span><span class="hud__m">16</span></div>
        <p class="hud__date"><span class="d1"{en("Fri 3 Oct 2025")}>Fr., 3. Okt. 2025</span><span class="d2"{en("Sat 4 Oct 2025")}>Sa., 4. Okt. 2025</span></p>
        <p class="hud__chapter">{CH[1][0]}</p>
        <div class="hud__scale">{hud_scale}<i class="hud__needle"></i></div>
      </aside>
      <div class="rows">
{timeline()}
        <div class="night__more reveal">
          <div><p{en("That was a selection. All 32 photos of the first night are in the gallery.")}>Das war eine Auswahl. Alle 32 Fotos der Premiere gibt es in der Galerie.</p><p class="credit"><span{en("Photos:")}>Fotos:</span> Thomas Laukat · <a href="https://www.lauk.at" target="_blank" rel="noopener">lauk.at</a>. <span{en(f'Would you rather not appear in a photo? <a href="mailto:{MAIL}">Write to us</a> and we will take it down.')}>Du möchtest auf einem Foto nicht zu sehen sein? <a href="mailto:{MAIL}">Schreib uns</a>, dann nehmen wir es herunter.</span></p></div>
          <button class="btn btn--ghost" type="button" data-lb="a:1816" data-lb-grid-open>{I["grid"]}<span{en("See all 32 photos")}>Alle 32 Fotos ansehen</span></button>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ============ VOL. II IN BILDERN ============ -->
<section class="vol2" id="vol2" data-theme="night" aria-labelledby="h-vol2">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow reveal"{en("Vol. II · 17 October 2026 · Event-Fabrik Bardowick")}>Vol. II · 17. Oktober 2026 · Event-Fabrik Bardowick</p>
      <h2 class="display h2 reveal" id="h-vol2"{en("<em>Back to Disco.</em><br>The second night.")}><em>Back to Disco.</em><br>Die zweite Nacht.</h2>
      <p class="lede reveal"{en("Five chapters, with pictures from the film of the night. The photos of that evening are in Kerstin’s album in the Facebook group.")}>Fünf Kapitel, mit Bildern aus dem Film des Abends. Die Fotos der Nacht stehen in Kerstins Album in der Facebook-Gruppe.</p>
      <p class="night__jump reveal"><button class="link-arrow" type="button" data-film>{ico("play", 15)}<span{en("Watch the film · 1:53")}>Den Film ansehen · 1:53</span></button><button class="link-arrow" type="button" data-lb="b:{VOL2[0]}" data-lb-grid-open>{ico("grid")}<span{en("All 32 pictures at a glance")}>Alle 32 Bilder auf einen Blick</span></button><a class="link-arrow" href="{FB_ALBUM}" target="_blank" rel="noopener"><span{en("Photo album in the Facebook group")}>Fotoalbum in der Facebook-Gruppe</span>{ico("ext", 16)}</a></p>
    </header>
    <figure class="v2quote reveal">
      <blockquote{en("“I’m so happy about all the feedback, so many kind words from people who were so moved.”")}>„Ich freue mich so über das ganze Feedback, so viele liebe Worte von Menschen, die so berührt sind.“</blockquote>
      <figcaption{en("Kerstin, in the film of Vol. II")}>Kerstin im Film von Vol. II</figcaption>
    </figure>
    <div class="v2s">
{vol2_chapters()}
    </div>
    <div class="vol2__more reveal">
      <button class="btn btn--ghost" type="button" data-lb="b:{VOL2[0]}" data-lb-grid-open>{I["grid"]}<span{en("See all 32 pictures")}>Alle 32 Bilder ansehen</span></button>
      <a class="link-arrow" href="#story"><span{en("Pictures and a clip for your story")}>Bilder und Clip für deine Story</span>{ico("down", 16)}</a>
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
      <h2 class="display h2 reveal" id="h-stimmen"{en("What stays when the music stops.")}>Was bleibt, wenn die Musik aus ist.</h2>
      <p class="lede reveal"{en("Guests and artists, in their own words.")}>Gäste und Künstler, in ihren eigenen Worten.</p>
    </header>
    <div class="quotes">{quotes()}</div>
    <button class="btn btn--line more-btn" type="button" data-more="voices">{I["down"]}<span{en("Read more voices")}>Mehr Stimmen lesen</span></button>
    <div class="origins">
      <div>
        <h3 class="display origins__h reveal"{en("How far people travel for a good night.")}>So weit fährt man für eine gute Nacht.</h3>
        <p class="lede reveal"{en("From Flensburg to Garmisch, from Dresden to Aachen — and from London, Manchester and even South Africa. People who go a long way to share exactly this evening.")}>Von Flensburg bis Garmisch, von Dresden bis Aachen – und aus London, Manchester und sogar Südafrika. Menschen, die weite Wege auf sich nehmen, um genau diesen Abend gemeinsam zu erleben.</p>
      </div>
      <div>
        <ul class="origins__list">{origins()}</ul>
        <p class="origins__note"{en("As the crow flies to Lüneburg, rounded. Bars are to scale up to 620 miles (1,000 km); the bar for South Africa is cut short — it would be nine times as long.")}>Luftlinie bis Lüneburg, gerundet. Die Balken sind bis 1.000 km maßstäblich; der Balken für Südafrika ist gekürzt – er wäre neunmal so lang.</p>
      </div>
    </div>
  </div>
</section>

<!-- ============ KERSTIN & TEAM ============ -->
<section class="sec host" id="team" data-theme="paper" aria-labelledby="h-host">
  <div class="wrap">
    <div class="host__grid">
      <div class="host__pic reveal">
        <div class="frame"><img src="assets/img/brand/kerstin-720.webp" srcset="assets/img/brand/kerstin-420.webp 420w, assets/img/brand/kerstin-720.webp 720w, assets/img/brand/kerstin-960.webp 960w" sizes="(min-width:860px) 38vw, 88vw" width="{k["w"]}" height="{k["h"]}" alt="Kerstin Schütte lacht herzlich in die Kamera" data-en-alt="Kerstin Schütte laughing warmly at the camera" loading="lazy" decoding="async"></div>
        <figure class="host__film"><img src="assets/img/brand/kerstin-stage-420.webp" srcset="assets/img/brand/kerstin-stage-420.webp 420w, assets/img/brand/kerstin-stage-720.webp 720w" sizes="200px" width="720" height="720" alt="Kerstin lacht am Bühnenrand, vor ihr ein Mikrofon" data-en-alt="Kerstin laughing at the edge of the stage, a microphone in front of her" loading="lazy" decoding="async"><figcaption{en("At Vol. II, in the middle of it all")}>Bei Vol. II, mitten im Abend</figcaption></figure>
      </div>
      <div class="host__text">
        <p class="eyebrow reveal"{en("Your host")}>Die Gastgeberin</p>
        <h2 class="display h2 host__h reveal" id="h-host"{en("The person behind Soul meets Heide is me — <em>Kerstin.</em>")}>Hinter Soul meets Heide stehe ich – <em>Kerstin.</em></h2>
        <p class="reveal"{en("With a great passion for live music, the wish to bring people together — and to build a stage for exactly that.")}>Mit einer großen Leidenschaft für Live-Musik, dem Wunsch, Menschen zu verbinden – und eine Bühne dafür zu schaffen.</p>
        <p class="reveal"{en("It was never about putting on an event. It was about creating the evening I had been missing myself.")}>Es ging nie darum, ein Event zu machen. Sondern einen Abend zu schaffen, den man selbst vermisst hat.</p>
        <blockquote class="host__quote reveal"{en("“Soul meets Heide is my passion project — it came from deep in my heart.”")}>„Soul meets Heide ist mein Herzensprojekt – entstanden aus ganz tiefem Herzen.“</blockquote>
        <p class="host__sign reveal"{en("Kerstin Schütte · host")}>Kerstin Schütte · Gastgeberin</p>
      </div>
    </div>
    <div class="team reveal">
      <div class="team__lead"><h3 class="h3"{en("Evenings like this are never made alone.")}>Solche Abende entstehen nicht allein.</h3>
        <p{en("It takes people with a feel for detail, for atmosphere, for timing.")}>Es braucht Menschen mit Gespür für Details, für Atmosphäre, für Timing.</p>
        <p class="team__thanks"{en("Thank you to everyone at the bar, on the door, at the stove and on decorations who lends a hand on these nights.")}>Danke an alle an Bar, Einlass, Herd und Deko, die an diesen Abenden mit anpacken.</p></div>
      <ul class="team__roles">
        {team_names}
        <li><b{en("Sound · tech · visuals")}>Sound · Technik · Visuals</b><span>MSCCD Eventmanagement</span></li>
        <li><b{en("Photos 2025")}>Fotos 2025</b><span>Thomas Laukat</span></li>
        {film_row}
      </ul>
      <div class="team__pics">{team_pics}</div>
    </div>
  </div>
</section>

<!-- ============ ANREISE & HOTEL ============ -->
<section class="sec info" id="anreise" data-theme="paper" aria-labelledby="h-info">
  <div class="wrap">
    <header class="sec__head">
      <p class="eyebrow reveal"{en("Good to know · travel &amp; hotel")}>Gut zu wissen · Anreise &amp; Hotel</p>
      <h2 class="display h2 reveal" id="h-info"{en("Getting there. Settling in. <em>Sleeping in.</em>")}>Anreisen. Ankommen. <em>Ausschlafen.</em></h2>
      <p class="lede reveal" data-show="tba"{en("Venue and times for Vol. III are not set yet. So that you can plan anyway, this is how the weekend went so far: arrive, check in at the hotel, take the bus to the party and back at night, sleep in.")}>Ort und Zeiten für Vol. III stehen noch nicht fest. Damit du trotzdem planen kannst, steht hier, wie das Wochenende bisher lief: anreisen, im Hotel einchecken, mit dem Bus zur Party und nachts zurück, ausschlafen.</p>
      <p class="lede reveal" data-show="onsale soldout"{en("Arrive, check in at the hotel, take the bus to the party and back at night, sleep in: that is how the weekend went in 2026.")}>Anreisen, im Hotel einchecken, mit dem Bus zur Party und nachts zurück, ausschlafen: So lief das Wochenende 2026.</p>
      <p class="info__tools reveal"><button class="btn btn--ink btn--sm" type="button" data-share="infos">{I["share"]}<span{en("Send these details to friends")}>Diese Infos an Freunde schicken</span></button><button class="btn btn--line btn--sm" type="button" data-print>{I["print"]}<span{en("Print the essentials")}>Das Wichtigste drucken</span></button></p>
    </header>

    <div class="open reveal" data-show="tba">
      <div class="open__text">
        <p class="open__tag"><b>Vol. III</b><span{en("still open")}>noch offen</span></p>
        <h3{en("This will be settled with the date.")}>Das klärt sich mit dem Termin.</h3>
        <p{en("All of it will be here as soon as the date is set. Until then, everything below describes the first two nights.")}>Alles davon steht hier, sobald der Termin da ist. Bis dahin beschreibt alles Weitere die ersten beiden Nächte.</p>
      </div>
      <ul class="open__list">{open_list}</ul>
      <button class="btn btn--ink btn--sm open__btn" type="button" data-alarm>{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button>
    </div>

    <header class="then reveal">
      <h3 class="display then__h"{en("How it went <em>so far.</em>")}>So war es <em>bisher.</em></h3>
      <p{en("Vol. II on Saturday 17 October 2026 at the Event-Fabrik Bardowick. Each card says at the front what it describes.")}>Vol. II am Samstag, 17. Oktober 2026, in der Event-Fabrik Bardowick. Auf jeder Karte steht vorn, wofür sie gilt.</p>
    </header>

    <div class="info__grid">
      {card("2026", "Ort", "Venue", "Event-Fabrik Bardowick", "Event-Fabrik Bardowick", "Viti-Furth 2, 21357 Bardowick – direkt vor den Toren Lüneburgs. Eine Diskothek mit zwei Floors, mehreren Bars, Lounge und separatem Raucherbereich. Dazu gab es warmes Essen aus der großen Pfanne.", "Viti-Furth 2, 21357 Bardowick — right on Lüneburg’s doorstep. A club with two floors, several bars, a lounge and a separate smoking area. There was hot food from the big pan as well.", venue_links)}
      {card("2026", "Hotel", "Hotel", "Heide Hotel Reinstorf", "Heide Hotel Reinstorf", "Alte Schulstraße 6, 21400 Reinstorf – 2026 unser Zuhause fürs Wochenende, rund 20 km von der Event-Fabrik. Hier startete der Shuttle. Bei der Reservierung galt das Stichwort <b>„Soul meets Heide“</b>; Zimmerpreise und freie Zimmer nennt das Hotel direkt.", "Alte Schulstraße 6, 21400 Reinstorf — our home for the weekend in 2026, about 20 km (12 miles) from the Event-Fabrik. The shuttle started here. Guests booked with the keyword <b>“Soul meets Heide”</b>; the hotel tells you room rates and availability directly.", hotel_links, cls="card--wide")}
      {card("2026", "Shuttle", "Shuttle", "Mit dem Bus hin und zurück", "There and back by bus", "Der Bus fuhr um <b>20:00 Uhr</b> am Heide Hotel ab und um <b>02:00 Uhr</b> von der Event-Fabrik zurück – für <b>10 €</b> pro Person, hin und zurück. Die Bustickets gab es am Abend zwischen 19 und 20 Uhr in der Hotel-Lobby.", "The bus left the Heide Hotel at <b>8 pm</b> and left the Event-Fabrik again at <b>2 am</b> — <b>€10</b> per person for the return trip. Bus tickets were sold in the hotel lobby between 7 and 8 pm that evening.")}
      {card("2025", "Zeiten", "Times", "Wann was passierte", "What happened when", times, "", cls="card--times")}
      {card(("Bisher", "So far"), "Tickets", "Tickets", "Nur im Vorverkauf", "Advance sale only", "Tickets gab es über Eventim Light. Die Premiere war ausverkauft, eine Abendkasse gab es an beiden Abenden nicht." + PRICE_DE, "Tickets were sold through Eventim Light. The first night sold out, and there were no tickets on the door on either night." + PRICE_EN, tix_links, cls="card--dup")}
      {card("2026", "Anreise", "Getting there", "Auto, Bahn, Flugzeug", "Car, train, plane", travel_rows, "", cls="card--full")}
      {card("Vol. III", "Barriere&shy;freiheit", "Accessi&shy;bility", "Sag uns, was du brauchst", "Tell us what you need", "Stufen und Sitzgelegenheiten hängen vom Ort ab, und der ist für Vol. III noch offen. Bei Vol. II gab es bewegtes Bühnenlicht mit schnellen Wechseln, wie im Film zu sehen. Wenn du etwas Bestimmtes brauchst, ruf an oder schreib – gern schon jetzt.", "Steps and seating depend on the venue, which is still open for Vol. III. Vol. II had moving stage lights with fast changes, as you can see in the film. If you need something in particular, call or write — now is fine.", cls="card--acc")}
      {card("", "Kontakt", "Contact", "Noch Fragen?", "Any questions?", "Zu Tickets, Anreise oder dem Abend: Schreib oder ruf einfach an. Kerstin antwortet persönlich.", "About tickets, travel or the night itself: just write or call. Kerstin answers personally.", contact_links, cid="kontakt", cls="card--wide")}
    </div>
    <div class="route reveal">
      <div><h3{en("Between Hamburg and the heath.")}>Zwischen Hamburg und der Heide.</h3>
        <p{en("Bardowick lies about 45 km (28 miles) south-east of Hamburg and six kilometres from Lüneburg. From the Heide Hotel Reinstorf it is roughly 20 km (12 miles) — the route the shuttle took in 2026.")}>Bardowick liegt rund 45 km südöstlich von Hamburg und sechs Kilometer vor Lüneburg. Vom Heide Hotel Reinstorf sind es etwa 20 km – die Strecke, die der Shuttle 2026 fuhr. <small class="route__note"{en("Sketch, not to scale.")}>Skizze, nicht maßstäblich.</small></p></div>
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
        <h2 class="display h2 reveal" id="h-news"{en("Where the soul family meets.")}>Wo die Soul{NB}Familie sich trifft.</h2>
        <p class="lede reveal"{en(str(NEWS["members"]) + " members and music every day. Kerstin’s posts from our Facebook group can be read right here, no account needed.")}>{NEWS["members"]} Mitglieder und täglich Musik. Kerstins Beiträge aus unserer Facebook-Gruppe liest du gleich hier, ganz ohne Konto.</p>
      </header>
      <div class="news__cta reveal"><a class="btn btn--ink" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Facebook group")}>Facebook-Gruppe</span></a><a class="btn btn--ink" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a><a class="link-arrow news__rss" href="feed.xml">{ico("rss", 16)}<span{en("Follow without an account: RSS feed")}>Ohne Konto mitlesen: RSS-Feed</span></a></div>
    </div>
    <div class="feed">
{posts()}
    </div>
    <p class="news__note"{en("Posts by the host, taken from the public Facebook group (as of " + dstr(NEWS["stand"])[1] + "). Reading them here sends no data to Facebook. Important news such as the date always appears on this page too.")}>Beiträge der Gastgeberin, übernommen aus der öffentlichen Facebook-Gruppe (Stand: {dstr(NEWS["stand"])[0]}). Beim Lesen hier werden keine Daten an Facebook übertragen. Wichtiges wie der Termin steht immer auch hier auf der Seite.</p>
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
        <h2 class="display h2 reveal" data-show="soldout"{en("Sold <em>out.</em>")}>Ausverkauft.</h2>
        <p class="lede reveal" data-show="tba"{en("The date isn’t set yet. As soon as it is, you will find it here, in the group and on Instagram, together with the day ticket sales begin. Tickets are sold right on this page. The first night sold out and there were no tickets on the door on either night, so ask to be notified and you won’t miss a thing.")}>Der Termin steht noch nicht fest. Sobald er steht, findest du ihn hier, in der Gruppe und auf Instagram – zusammen mit dem Tag, an dem der Vorverkauf beginnt. Die Tickets gibt es dann direkt auf dieser Seite. Die Premiere war ausverkauft, eine Abendkasse gab es an beiden Abenden nicht: Lass dir Bescheid geben, dann verpasst du nichts.</p>
        <p class="lede reveal" data-show="onsale soldout"><b data-bind="date-long"></b> · <span data-bind="venue"></span>. <span data-show="onsale"{en("Tickets are sold through Eventim Light — right here, no detours.")}>Der Vorverkauf läuft über Eventim Light – direkt hier, ohne Umweg.</span></p>
        <dl class="tix__facts reveal" data-show="onsale soldout"><div data-row><dt>Live</dt><dd data-bind="live-full"></dd></div><div data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div><div data-row><dt{en("Price")}>Preis</dt><dd data-bind="price-full"></dd></div></dl>
        <div class="tix__actions reveal" data-show="tba soldout">
          <button class="btn btn--ink" type="button" data-alarm>{I["bell"]}<span{en("Notify me")}>Sag mir Bescheid</span></button>
          <button class="btn btn--line" type="button" data-share="infos">{I["share"]}<span{en("Send to friends")}>An Freunde schicken</span></button>
        </div>
        <div class="tix__actions reveal" data-show="onsale">
          <a class="btn btn--ink" href="#shop" data-shop-load>{I["ticket"]}<span{en("Choose tickets")}>Tickets auswählen</span></a>
          <button class="btn btn--line" type="button" data-ics>{I["cal"]}<span{en("Add to calendar")}>In den Kalender</span></button>
          <button class="btn btn--line" type="button" data-share="infos">{I["share"]}<span{en("Send to friends")}>An Freunde schicken</span></button>
        </div>
        <p class="tix__fine reveal" data-show="onsale"><b data-bind="countdown"></b> <span{en("Advance sale only — there were no tickets on the door at the previous nights.")}>Nur im Vorverkauf – eine Abendkasse gab es bisher nicht.</span></p>
      </div>
      <div class="ticket reveal" aria-hidden="true">
        <div class="ticket__top">{img("film", "ball", "430px", "", "", extra=' class="bg"')}
          <p class="ticket__row"><span{en("Admit one")}>Eintritt für eine Person</span><span>Nº <span data-bind="num">003</span></span></p>
          <p class="ticket__vol" data-show="tba">Vol. <em>III</em></p>
          <p class="ticket__vol" data-show="onsale soldout" data-bind="edition"></p>
          {word_use("ticket__logo")}
        </div>
        <div class="ticket__stub">
          <dl class="ticket__facts">
            <div><dt{en("Date")}>Datum</dt><dd data-bind="date-short"></dd></div>
            <div><dt{en("Venue")}>Ort</dt><dd data-bind="venue"></dd></div>
            <div data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div>
            <div><dt{en("Music")}>Musik</dt><dd>Soul · Funk · Disco</dd></div>
            <div><dt>Tickets</dt><dd{en("Advance sale only")}>Nur Vorverkauf</dd></div>
          </dl>
          <div class="ticket__bar"></div>
        </div>
      </div>
    </div>
    <div class="how reveal" id="kartenkauf">
      <h3 class="h3"{en("How buying tickets works")}>So läuft der Kartenkauf</h3>
      <ol class="how__steps">
        <li><b{en("Choose")}>Auswählen</b><span data-show="tba soldout"{en("As soon as sales open, the Eventim Light shop appears right here on this page, in your browser’s language. You choose how many tickets you want and see the final price before you pay.")}>Sobald der Vorverkauf startet, erscheint der Shop von Eventim Light direkt hier auf der Seite. Du wählst, wie viele Tickets du möchtest, und siehst den Endpreis, bevor du bezahlst.</span><span data-show="onsale"{en("The Eventim Light shop opens right here on this page, in your browser’s language. You choose how many tickets you want and see the final price before you pay.")}>Der Shop von Eventim Light öffnet sich direkt hier auf der Seite. Du wählst, wie viele Tickets du möchtest, und siehst den Endpreis, bevor du bezahlst.</span></li>
        <li><b{en("Pay")}>Bezahlen</b><span{en("According to Eventim Light: PayPal, Klarna, credit card (Visa, Mastercard), Apple Pay or Google Pay. If a payment from abroad fails, write to Kerstin.")}>Laut Eventim Light per PayPal, Klarna, Sofortüberweisung, Kreditkarte (Visa, Mastercard), Apple Pay oder Google Pay.</span></li>
        <li><b{en("Receive")}>Bekommen</b><span{en("Your tickets arrive by email straight away, as PDFs; if you order for several people, they all go to your address. Print them, show them on your phone or save them to Apple Wallet or Google Wallet.")}>Deine Tickets kommen sofort als PDF per E-Mail; bestellst du für mehrere, kommen alle an deine Adresse. Du kannst sie ausdrucken, auf dem Handy zeigen oder in Apple Wallet oder Google Wallet speichern.</span></li>
      </ol>
      <p class="how__help"><span{en("Stuck while ordering, someone drops out, or you want to know about passing on or returning a ticket? Call or write to Kerstin; she answers personally:")}>Du kommst beim Bestellen nicht weiter, jemand fällt aus, oder du möchtest wissen, wie es mit Weitergabe und Rückgabe aussieht? Ruf Kerstin an oder schreib ihr, sie antwortet persönlich:</span> {help_line}<span class="how__sup"{en(" Questions about a finished order are also answered by Eventim Light’s support via the contact form in the shop.")}> Fragen zu einer abgeschlossenen Bestellung beantwortet auch der Support von Eventim Light über das Kontaktformular im Shop.</span></p>
    </div>
  </div></div>
  <div class="tix__dusk" data-theme="night"><div class="wrap">
    <div class="shop reveal" id="shop" data-show="onsale">
      <div class="shop__gate">
        <div>
          <h3{en("Choose your tickets")}>Tickets auswählen</h3>
          <p{en("The shop belongs to Eventim Light and opens right here. Only when you open it does your browser connect to Eventim, as with any online shop. It follows your browser’s language, so it should appear in English.")}>Der Shop gehört zu Eventim Light und öffnet sich direkt hier. Erst wenn du ihn öffnest, verbindet sich dein Browser mit Eventim – wie bei jedem Online-Shop.</p>
        </div>
        <button class="btn btn--ink" type="button" data-shop-load>{I["ticket"]}<span{en("Open the ticket shop")}>Ticketshop öffnen</span></button>
        <p class="shop__alt"><a class="link-arrow" href="{EVENTIM_DIRECT}" target="_blank" rel="noopener"><span{en("Or buy directly at Eventim Light")}>Oder direkt bei Eventim Light kaufen</span>{ico("ext", 16)}</a></p>
      </div>
      <div class="shop__frame" aria-live="polite"></div>
    </div>
  </div></div>
</section>
</main>

{footer_html()}
{dialogs()}
<script type="application/json" id="smh-config">{json.dumps(cfg, ensure_ascii=False)}</script>
<script type="application/json" id="smh-gallery">{json.dumps(gallery_data(), ensure_ascii=False)}</script>
<script src="assets/js/main.js?v={VERSION}" defer></script>
</body>
</html>
''')
    return "".join(S)


# ------------------------------------------------------------------ Rechtsseiten
LEGAL_JS = '''<script>
(function(){var d=document,r=d.documentElement;r.classList.remove('no-js');
var p=new URLSearchParams(location.search),l=p.get('lang');try{l=l||localStorage.getItem('smh-lang')}catch(e){}
l=l||((navigator.language||'de').toLowerCase().indexOf('de')===0?'de':'en');if(l!=='en')l='de';
var els=[].slice.call(d.querySelectorAll('[data-en]'));els.forEach(function(e){e.dataset.de=e.innerHTML});
var at=[];['aria-label'].forEach(function(a){[].forEach.call(d.querySelectorAll('[data-en-'+a+']'),function(e){at.push([e,a,e.getAttribute(a),e.getAttribute('data-en-'+a)])})});
function set(){r.lang=l;els.forEach(function(e){e.innerHTML=l==='en'?e.dataset.en:e.dataset.de});at.forEach(function(x){x[0].setAttribute(x[1],l==='en'?x[3]:x[2])});
[].forEach.call(d.querySelectorAll('.lang button'),function(b){b.setAttribute('aria-pressed',String(b.dataset.lang===l))})}
d.addEventListener('click',function(e){var b=e.target.closest('.lang button');if(b){l=b.dataset.lang;try{localStorage.setItem('smh-lang',l)}catch(x){}set()}
if(e.target.closest('.head__menu'))d.getElementById('menu').showModal();var c=e.target.closest('[data-close]');if(c)c.closest('dialog').close()});
set()})();
</script>'''


def legal_page(title_de, title_en, body, base=""):
    return (head_html(f"{title_de} – Soul meets Heide", f"{title_en} – Soul meets Heide", title_de + " – Soul meets Heide", title_en + " – Soul meets Heide", base=base)
            + header_html(home="./")
            + f'<main id="inhalt" class="legal" data-theme="paper"><div class="wrap legal__wrap"><p class="eyebrow"><a href="./"{en("← Back to the homepage")}>← Zurück zur Startseite</a></p>{body}</div></main>\n'
            + footer_html(home="./") + LEGAL_JS + "\n</body>\n</html>\n")


def impressum():
    b = f'''<h1 class="display h2"{en("Legal notice")}>Impressum</h1>
<p><b>Kerstin Schütte Veranstaltungen</b><br>Ovelgönner Weg 65<br>21335 Lüneburg<br><span{en("Owner: Kerstin Schütte")}>Inhaberin: Kerstin Schütte</span></p>
<p><span{en("Phone:")}>Telefon:</span> <a href="tel:+491726559899">+49 172 6559899</a><br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
<p{en("Responsible for the content: Kerstin Schütte")}>Verantwortlich für den Inhalt: Kerstin Schütte</p>
<h2 class="h3"{en("Social media and other online presences")}>Social Media und andere Onlinepräsenzen</h2>
<p><span{en("This legal notice also applies to the following social media presences:")}>Dieses Impressum gilt auch für die folgenden Social-Media-Präsenzen:</span> <a href="{FB}" target="_blank" rel="noopener"{en("Facebook group “Soul meets Heide”")}>Facebook-Gruppe „Soul meets Heide“</a>, <a href="{IG}" target="_blank" rel="noopener">Instagram</a></p>
<h2 class="h3"{en("Liability and intellectual property")}>Haftungs- und Schutzrechtshinweise</h2>
<p{en("Disclaimer: The contents of these pages were created with care and to the best of our knowledge, but serve information purposes only and have no legally binding effect, unless they are legally required information (such as this legal notice or the privacy policy). We reserve the right to change or delete the contents in whole or in part, as far as contractual obligations remain unaffected. All offers are non-binding.")}>Haftungsausschluss: Die Inhalte unserer Seiten wurden sorgfältig und nach unserem aktuellen Kenntnisstand erstellt, dienen jedoch nur der Information und entfalten keine rechtlich bindende Wirkung, sofern es sich nicht um gesetzlich verpflichtende Informationen (z. B. das Impressum, die Datenschutzerklärung oder verpflichtende Belehrungen von Verbrauchern) handelt. Wir behalten uns vor, die Inhalte vollständig oder teilweise zu ändern oder zu löschen, soweit vertragliche Verpflichtungen unberührt bleiben. Alle Angebote sind freibleibend und unverbindlich.</p>
<p{en("Links to other websites: The contents of external websites to which we refer directly or indirectly are outside our area of responsibility. The respective provider or operator is always responsible for the content of linked pages.")}>Links auf fremde Webseiten: Die Inhalte fremder Webseiten, auf die wir direkt oder indirekt verweisen, liegen außerhalb unseres Verantwortungsbereiches. Für die Inhalte der verlinkten Seiten ist stets der jeweilige Anbieter oder Betreiber der Seiten verantwortlich.</p>
<h2 class="h3"{en("Credits")}>Bildnachweise</h2>
<p><span{en("Photos of the first night 2025:")}>Fotos der Premiere 2025:</span> Thomas Laukat (<a href="https://www.lauk.at" target="_blank" rel="noopener">lauk.at</a>). <span{en("Pictures of Vol. II: stills from the aftermovie. Typefaces: Fraunces and Archivo (SIL Open Font License).")}>Bilder von Vol. II: Standbilder aus dem Aftermovie. Schriften: Fraunces und Archivo (SIL Open Font License).</span></p>
<h2 class="h3"{en("Consumer dispute resolution")}>Verbraucherstreitbeilegung</h2>
<p{en("We are neither obliged nor willing to take part in dispute resolution proceedings before a consumer arbitration board.")}>Wir sind zur Teilnahme an einem Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle weder verpflichtet noch bereit.</p>'''
    return legal_page("Impressum", "Legal notice", b)


def datenschutz():
    b = f'''<h1 class="display h2"{en("Privacy")}>Datenschutz</h1>
<p class="lede"{en("In short: this site sets no cookies, uses no tracking and embeds nothing from other providers until you ask for it.")}>Kurz gesagt: Diese Seite setzt keine Cookies, nutzt kein Tracking und bindet nichts von anderen Anbietern ein, bevor du es willst.</p>
<h2 class="h3"{en("Who is responsible")}>Verantwortliche</h2>
<p>Kerstin Schütte Veranstaltungen, Ovelgönner Weg 65, 21335 Lüneburg · <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2 class="h3"{en("Visiting the site")}>Aufruf der Seite</h2>
<p{en("The site consists of static files. When you open it, the hosting provider (currently GitHub Pages, GitHub Inc., USA) technically processes your IP address, the time and the requested file in order to deliver the page and keep it secure. Legal basis: our legitimate interest in running the site (Art. 6(1)(f) GDPR). Data may be transferred to the USA in the process; GitHub describes the basis for this and how long it keeps access data in its " + GH_PRIV_EN + ". We ourselves create no visitor statistics and have no access to these logs.")}>Die Seite besteht aus statischen Dateien. Beim Aufruf verarbeitet der Hosting-Anbieter (derzeit GitHub Pages, GitHub Inc., USA) technisch notwendig deine IP-Adresse, den Zeitpunkt und die abgerufene Datei, um die Seite auszuliefern und abzusichern. Rechtsgrundlage ist unser berechtigtes Interesse am Betrieb der Seite (Art. 6 Abs. 1 lit. f DSGVO). Dabei können Daten in die USA übermittelt werden; auf welcher Grundlage und wie lange GitHub Zugriffsdaten speichert, beschreibt GitHub in seiner <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">Datenschutzerklärung</a>. Wir selbst erstellen keine Besucherstatistiken und haben keinen Zugriff auf diese Protokolle.</p>
<h2 class="h3"{en("No cookies, no tracking")}>Keine Cookies, kein Tracking</h2>
<p{en("We set no cookies and use no analytics or advertising services. Fonts, photos and the film are served by this site itself. Your browser only remembers two settings on your own device (the language and whether you have paused motion). They are not transmitted to us.")}>Wir setzen keine Cookies und nutzen keine Analyse- oder Werbedienste. Schriften, Fotos und der Film werden von dieser Seite selbst ausgeliefert. Dein Browser merkt sich lediglich zwei Einstellungen auf deinem eigenen Gerät (die Sprache und ob du die Bewegung angehalten hast). Sie werden nicht an uns übertragen.</p>
<h2 class="h3"{en("Date notification and contact by email")}>Termin-Nachricht und Kontakt per E-Mail</h2>
<p{en("If you write to us or ask to be notified about the date, we use your email address and message only to answer you and to tell you the date and the start of ticket sales for Vol. III. After that we delete your address, or earlier if you ask us to. If you would like to hear about later editions too, simply say so in your message. Legal basis: your request (Art. 6(1)(b) GDPR) and, for the notification, your consent (Art. 6(1)(a) GDPR), which you can withdraw at any time by email.")}>Wenn du uns schreibst oder dir Bescheid geben lässt, verwenden wir deine E-Mail-Adresse und Nachricht nur, um dir zu antworten und dir Termin und Vorverkaufsstart von Vol. III mitzuteilen. Danach löschen wir deine Adresse – auf Wunsch auch früher. Wer auch bei späteren Ausgaben Bescheid bekommen möchte, schreibt das einfach in die Nachricht. Rechtsgrundlage ist deine Anfrage (Art. 6 Abs. 1 lit. b DSGVO) und bei der Termin-Nachricht deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO), die du jederzeit per E-Mail widerrufen kannst.</p>
<h2 class="h3"{en("Calendar subscription and RSS")}>Kalender-Abo und RSS</h2>
<p{en("If you subscribe to the calendar or the RSS feed, your calendar or reader app regularly fetches a file from this site. This is treated like any other visit; we do not learn who subscribes.")}>Wenn du den Kalender oder den RSS-Feed abonnierst, ruft deine Kalender- oder Lese-App regelmäßig eine Datei von dieser Seite ab. Das wird wie jeder andere Seitenaufruf behandelt; wir erfahren nicht, wer abonniert.</p>
<h2 class="h3"{en("Ticket shop (Eventim Light)")}>Ticketshop (Eventim Light)</h2>
<p{en("Tickets are sold through Eventim Light. On every visit the shop is embedded only after you press the button to open it. From then on, your browser exchanges data directly with Eventim (CTS EVENTIM), which may set its own cookies and asks for your consent itself. Eventim’s privacy policy applies to the purchase; you will find it in the shop.")}>Der Ticketverkauf läuft über Eventim Light. Der Shop wird bei jedem Besuch erst eingebunden, wenn du den Knopf zum Öffnen drückst. Ab dann tauscht dein Browser Daten direkt mit Eventim (CTS EVENTIM) aus; Eventim kann eigene Cookies setzen und fragt dafür selbst nach deiner Einwilligung. Für den Kauf gelten die Datenschutzhinweise von Eventim, die du im Shop findest.</p>
<h2 class="h3"{en("Links to other sites")}>Links zu anderen Seiten</h2>
<p{en("The news section shows the host’s posts as plain text. Nothing from other providers is loaded while you read. Data only goes to Facebook, Instagram, YouTube, Mixcloud, Mi-Soul, Google (Maps, Calendar, Gmail), Outlook, Deutsche Bahn, the Lüneburg tourist office or the hotel when you follow one of the links. Their privacy policies then apply.")}>Der News-Bereich zeigt die Beiträge der Gastgeberin als reinen Text. Beim Lesen wird nichts von anderen Anbietern geladen. Daten gehen erst dann an Facebook, Instagram, YouTube, Mixcloud, Mi-Soul, Google (Maps, Kalender, Gmail), Outlook, die Deutsche Bahn, die Lüneburg-Touristik oder das Hotel, wenn du einem der Links folgst. Dort gelten deren Datenschutzhinweise.</p>
<h2 class="h3"{en("Photos and film")}>Fotos und Film</h2>
<p{en("The photos and the film show guests of our events. We publish them because we have a legitimate interest in showing what these nights are like (Art. 6(1)(f) GDPR). You can object at any time: if you appear in a picture and would rather not, write to us and we will take it down.")}>Die Fotos und der Film zeigen Gäste unserer Veranstaltungen. Wir veröffentlichen sie, weil wir ein berechtigtes Interesse daran haben zu zeigen, wie diese Abende sind (Art. 6 Abs. 1 lit. f DSGVO). Du kannst jederzeit widersprechen: Wenn du auf einem Bild zu sehen bist und das nicht möchtest, schreib uns – wir nehmen es herunter.</p>
<h2 class="h3"{en("Your rights")}>Deine Rechte</h2>
<p{en("You have the right to information, correction, deletion, restriction of processing, data portability and objection. An email to the address above is enough. You can also complain to a data protection authority, for example the State Commissioner for Data Protection of Lower Saxony.")}>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Eine E-Mail an die Adresse oben genügt. Außerdem kannst du dich bei einer Datenschutzaufsichtsbehörde beschweren, zum Beispiel beim Landesbeauftragten für den Datenschutz Niedersachsen.</p>
<p class="legal__stand"{en("As of December 2026")}>Stand: Dezember 2026</p>'''
    return legal_page("Datenschutz", "Privacy", b)


def notfound():
    """404-Seite. Sie wird unter beliebigen Adressen ausgeliefert, deshalb mit fester Basisadresse (site.url)."""
    b = f'''<h1 class="display h2"{en("No music playing <em>here.</em>")}>Hier spielt <em>keine Musik.</em></h1>
<p class="lede"{en("This page doesn’t exist (any more). The night, the film and everything about tickets are on the homepage.")}>Diese Seite gibt es nicht (mehr). Die Nacht, den Film und alles zu Tickets findest du auf der Startseite.</p>
<p><a class="btn btn--ink" href="./"><span{en("To the homepage")}>Zur Startseite</span></a></p>'''
    return legal_page("Seite nicht gefunden", "Page not found", b, base=f'\n<base href="{SITE.get("url", "/")}">')


# ------------------------------------------------------------------ Kalender-Abo und RSS
def ics():
    def e(t):
        return str(t).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")

    def ev(uid, d, summary, loc, desc=""):
        d2 = (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).strftime("%Y%m%d")
        rows = ["BEGIN:VEVENT", f"UID:{uid}@soulmeetsheide.com", "DTSTAMP:20261226T120000Z", f"DTSTART;VALUE=DATE:{d.replace('-', '')}", f"DTEND;VALUE=DATE:{d2}", f"SUMMARY:{e(summary)}"]
        if loc:
            rows.append(f"LOCATION:{e(loc)}")
        if desc:
            rows.append(f"DESCRIPTION:{e(desc)}")
        return rows + [f"URL:{SITE.get('url', '')}", "END:VEVENT"]
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Soul meets Heide//Kalender//DE", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:Soul meets Heide", "X-WR-CALDESC:Termine von Soul meets Heide – Lüneburgs Soul Night", "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
    L += ev("smh-001", "2025-10-03", "Soul meets Heide Vol. I – live: D-Train", "Embsen bei Lüneburg")
    L += ev("smh-002", "2026-10-17", "Soul meets Heide Vol. II – live: The British Collective", "Event-Fabrik Bardowick, Viti-Furth 2, 21357 Bardowick")
    if EV.get("presaleStart"):
        L += ev("smh-003-vvk", EV["presaleStart"], f"Soul meets Heide {EV.get('edition', '')}: Vorverkauf startet", "", "Tickets nur im Vorverkauf: " + SITE.get("url", ""))
    if EV.get("date"):
        live = " · ".join(EV.get("lineup", {}).get("live", []))
        L += ev("smh-003", EV["date"], f"Soul meets Heide {EV.get('edition', '')}" + (f" – live: {live}" if live else ""),
                ", ".join(x for x in (EV.get("venue"), EV.get("city")) if x), "Tickets nur im Vorverkauf: " + SITE.get("url", ""))
    L.append("END:VCALENDAR")
    return "\r\n".join(L) + "\r\n"


def rss():
    """News-Feed. Die Einträge führen auf diese Seite; der Link zum Facebook-Original steht im Text."""
    url = SITE.get("url", "")
    items = []
    if EV.get("date"):
        dde = dstr(EV["date"])[0]
        where = ", ".join(x for x in (EV.get("venue"), EV.get("city")) if x)
        items.append(f"<item><title>{esc('Der Termin steht: Soul meets Heide ' + EV.get('edition', '') + ' am ' + dde)}</title><link>{url}#tickets</link><guid isPermaLink=\"false\">smh-termin-{EV['date']}</guid>"
                     f"<description>{esc(dde + (' · ' + where if where else '') + '. Tickets gibt es nur im Vorverkauf: ' + url + '#tickets')}</description></item>")
    if EV.get("presaleStart"):
        items.append(f"<item><title>{esc('Vorverkauf für Soul meets Heide ' + EV.get('edition', '') + ' startet am ' + dstr(EV['presaleStart'])[0])}</title><link>{url}#tickets</link><guid isPermaLink=\"false\">smh-vvk-{EV['presaleStart']}</guid>"
                     f"<description>{esc('Tickets gibt es nur im Vorverkauf: ' + url + '#tickets')}</description></item>")
    for p in NEWS["posts"]:
        y, m, d = map(int, p["date"].split("-"))
        pub = datetime.datetime(y, m, d, 10, 0).strftime("%a, %d %b %Y %H:%M:%S +0100")
        title = p["de"].split("\n")[0][:90]
        items.append(f"<item><title>{esc(title)}</title><link>{url}#news</link><guid isPermaLink=\"false\">{esc(p['url'])}</guid><pubDate>{pub}</pubDate>"
                     f"<description>{esc(p['de'] + chr(10) + chr(10) + 'Original in der Facebook-Gruppe: ' + p['url'])}</description></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Soul meets Heide – News</title>'
            f'<link>{url}</link><description>Neues von Soul meets Heide – Lüneburgs Soul Night. Termin und Vorverkaufsstart erscheinen hier als eigene Einträge.</description><language>de</language>'
            + "".join(items) + "</channel></rss>\n")


MONTHS = "|".join(MON_DE + MON_EN)


def typo(h):
    """Geschützte Leerzeichen: „45 km“, „20 Uhr“, „10 €“, „8 pm“, „Vol. III“, „3. Oktober“ bleiben zusammen."""
    nb = "\u00a0"
    h = re.sub(r"(\d) (km|Uhr|€)(?![\w-])", r"\1" + nb + r"\2", h)
    h = re.sub(r"(?<![\d:])(\d{1,2}) (am|pm)\b", r"\1" + nb + r"\2", h)
    h = re.sub(r"\bVol\. (I{1,3}|IV|V)\b", "Vol." + nb + r"\1", h)
    h = re.sub(r"(?<![\w-])(A|B|RB) (\d{1,3})(?![\d:])", r"\1" + nb + r"\2", h)
    h = h.replace("E-Mail", "E\u2011Mail")
    h = re.sub(r"(?<![\d.])(\d{1,2}\.) (" + MONTHS + r")\b", r"\1" + nb + r"\2", h)
    h = re.sub(r"(?<![\d.])(\d{1,2}) (" + MONTHS + r")\b", r"\1" + nb + r"\2", h)
    return h


if __name__ == "__main__":
    outs = {"index.html": typo(page()), "impressum.html": typo(impressum()), "datenschutz.html": typo(datenschutz()), "404.html": typo(notfound()), "feed.xml": rss()}
    for name, content in outs.items():
        open(os.path.join(SITE_DIR, name), "w", encoding="utf-8").write(content)
        print("geschrieben:", name, f"({len(content) / 1024:.0f} KB)")
    open(os.path.join(SITE_DIR, "soul-meets-heide.ics"), "w", encoding="utf-8", newline="").write(ics())
    print("geschrieben: soul-meets-heide.ics")
