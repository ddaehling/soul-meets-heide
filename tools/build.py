#!/usr/bin/env python3
"""Baut die Website aus den Inhalten in src/ (event.json, news.json, images.json, logo_data.json).

Aufruf:  python3 tools/build.py
Erzeugt: site/index.html, site/impressum.html, site/datenschutz.html, site/404.html, site/feed.xml, site/soul-meets-heide.ics
Die Seite ist deutsch. Zu jedem Text steht hier auch eine englische Fassung, die Gäste über den Schalter „EN“ einblenden können.
Fotos: Auf der Seite erscheinen nur die Fotos, die Kerstin ausgewählt hat (src/images.json, erzeugt von tools/images.py).
Schreibregeln für die Texte stehen in der README.md.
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
def img(pid, sizes, alt, alt_en, lazy=True, extra=""):
    """Ein Foto aus Kerstins Auswahl in allen vorhandenen Größen."""
    m = IMG["photos"][pid]
    base = f"assets/img/photos/p{pid}"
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
    "pause": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M5.6 4.5h4.9v15H5.6zM13.5 4.5h4.9v15h-4.9z"/></svg>',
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
TIX_LAST_DE = ("Zuletzt lief der Vorverkauf über Eventim Light" + (f"; die ersten Tickets kosteten <b>{EB} €</b> (Early Bird)" if EB else "")
               + (f", danach <b>{(EVENT.get('history') or {}).get('vol2Regular')} €</b>" if EB and (EVENT.get("history") or {}).get("vol2Regular") else "") + ".")
TIX_LAST_EN = ("Last time, tickets were sold through Eventim Light" + (f"; the first ones cost <b>€{EB}</b> (early bird)" if EB else "")
               + (f", later ones <b>€{(EVENT.get('history') or {}).get('vol2Regular')}</b>" if EB and (EVENT.get("history") or {}).get("vol2Regular") else "") + ".")
PRICE_DE = f" 2026 kosteten die ersten Tickets (Early Bird) <b>{EB} €</b>." if EB else ""
PRICE_EN = f" In 2026 the first tickets (early bird) cost <b>€{EB}</b>." if EB else ""
HIST = EVENT.get("history") or {}
REG = HIST.get("vol2Regular")          # regulärer Preis von Vol. II, sobald Kerstin ihn nennt
if EB and REG:
    PRICE_DE += f" Danach kosteten sie <b>{REG} €</b>."
    PRICE_EN += f" After that they cost <b>€{REG}</b>."
SITE_SHORT = SITE["url"].replace("https://", "").rstrip("/")          # Adresse der Seite für den Ausdruck
# Bildunterschrift des Fotos in Kerstins Abschnitt: mit Namen erst, wenn Kerstin sie einträgt (words.hostPhoto_de / _en)
HOST_CAP_DE = esc((EVENT.get("words") or {}).get("hostPhoto_de") or "Vor der Premiere 2025: Die Getränke werden kalt gestellt.")
HOST_CAP_EN = esc((EVENT.get("words") or {}).get("hostPhoto_en") or (EVENT.get("words") or {}).get("hostPhoto_de") or "Before Vol. I in 2025: the drinks go on ice.")
HERO_FILM = (EVENT.get("hero") or {}).get("film", True)          # stummer Ausschnitt aus dem Film in der Platte des Startbilds
PARK_DE, PARK_EN = EV.get("parking_de"), EV.get("parking_en")          # Satz zum Parken, sobald er feststeht
ROBOTS = '\n<meta name="robots" content="noindex">' if SITE.get("noindex") else ""
MAIL = EV["contact"]
FB, IG = EV["facebookGroup"], EV["instagram"]
MAIL_WBR = MAIL.replace("@", "@<wbr>")          # Umbruchstelle hinter dem @, falls die Zeile zu schmal ist
SUBJ_DE, SUBJ_EN = "Bitte Bescheid geben: Soul meets Heide Vol. III", "Soul meets Heide Vol. III: please let me know"
NOTIFY_DE, NOTIFY_EN = "Sagt mir Bescheid", "Let me know"          # der Knopf, mit dem sich Gäste für die Nachricht zum Termin melden
BODY_DE = "Hallo Kerstin,\r\n\r\nbitte gib mir Bescheid, sobald Termin und Vorverkauf für Soul meets Heide Vol. III feststehen.\r\n\r\nViele Grüße"
BODY_EN = "Hi Kerstin,\r\n\r\nplease let me know as soon as the date and ticket sales for Soul meets Heide Vol. III are announced.\r\n\r\nBest wishes"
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
MAPS_WALK = "https://www.google.com/maps/dir/?api=1&origin=Bahnhof+Bardowick&destination=Event-Fabrik+Bardowick%2C+Viti-Furth+2%2C+21357+Bardowick&travelmode=walking"          # Fußweg vom Bahnhof Bardowick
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
    """Sonnenstrahlen um die Platte. Im Logo sind es kurze Keile mit der Spitze nach außen; hier, groß und um ein bewegtes Bild,
    wirkten sie wie Zacken. Deshalb sind es im Startbild Lichtbahnen: innen schmal, außen breit, und sie laufen aus.
    Der Strahl senkrecht nach oben fehlt, weil dort die Kopfzeile liegt."""
    r0, r1, w0, w1 = 356, 600, 5, 44
    out = []
    for i, a in enumerate([12.5, 36.75, 59.5, 120.5, 143.25, 167.5]):
        r = math.radians(a)
        ux, uy = math.cos(r), -math.sin(r)
        px, py = -uy, ux
        pts = [(ux * r0 + px * w0 / 2, uy * r0 + py * w0 / 2), (ux * r1 + px * w1 / 2, uy * r1 + py * w1 / 2),
               (ux * r1 - px * w1 / 2, uy * r1 - py * w1 / 2), (ux * r0 - px * w0 / 2, uy * r0 - py * w0 / 2)]
        out.append(f'<path style="--i:{i}" d="M' + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + 'Z"/>')
    defs = (f'<defs><radialGradient id="rayfade" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r1}"><stop offset="{r0 / r1:.3f}" stop-color="#fff" stop-opacity=".85"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            '<mask id="raymask" maskUnits="userSpaceOnUse" x="-600" y="-640" width="1200" height="760"><rect x="-600" y="-640" width="1200" height="760" fill="url(#rayfade)"/></mask></defs>')
    return f'<svg class="hero__rays" viewBox="-600 -640 1200 760" aria-hidden="true">{defs}<g mask="url(#raymask)">{"".join(out)}</g></svg>'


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
<g class="jun-r" fill="#2B0745"><g transform="translate(456,-640)"><path d="{JUN}"/></g><g transform="translate(1444,166) scale(-.62,.62) translate(-940,-822)"><path d="{JUN}"/></g></g></g>
<g class="lyr"><path id="hp2" fill="url(#hg2)" d="M-40,262C140,204 320,212 520,266C700,314 860,304 1040,252C1220,200 1420,212 1640,266V560H-40Z"/><use href="#hp2" fill="url(#hth)" opacity=".24"/>
<g fill="#22043A"><g transform="translate(206,232) scale(.78) translate(-940,-822)"><path d="{JUN}"/></g></g></g>
<g class="lyr"><path id="hp3" fill="url(#hg3)" d="M-40,356C200,298 420,340 660,368C900,396 1160,322 1640,350V560H-40Z"/><use href="#hp3" fill="url(#hth)" opacity=".16"/></g>
<g class="lyr"><path fill="url(#hg4)" d="M-40,456C260,410 560,456 860,434C1160,412 1400,448 1640,428V560H-40Z"/></g>
</svg>'''

# ------------------------------------------------------------------ Zeitstrahl (Premiere 2025)
DT = f"D{NB}Train"
CAP = {  # id: (Bildunterschrift de, en, Alt de, Alt en). Eine Unterschrift steht nur da, wo sie mehr sagt als das Foto selbst (wer, was dahintersteckt);
       # sonst reicht die Uhrzeit. Die Beschreibung (Alt) ist für Vorleseprogramme und beschreibt, was zu sehen ist.
    "1816": ("", "", "Pinkes Neonschild „Let’s Dance!“ an einer lila angestrahlten Wand", "Pink neon sign reading “Let’s Dance!” on a purple-lit wall"),
    "1832": ("Die Getränke werden kalt gestellt.", "The drinks go on ice.", "Zwei Frauen stellen Flaschen in einen Kühler, davor lila Luftballons", "Two women putting bottles into a cooler, purple balloons in front"),
    "1915": ("", "", "Rotes Neonschild „Follow the call of the discoball“ an einer dunklen Wand", "Red neon sign reading “Follow the call of the discoball” on a dark wall"),
    "1916": ("Die Gäste kommen an.", "Guests arriving.", "Ein Gast mit Hut öffnet lachend seinen Mantel", "A guest in a hat opens his coat, laughing"),
    "1920": ("", "", "Neonschild „Follow the call of the discoball“ in pinkem Licht", "Neon sign “Follow the call of the discoball” in pink light"),
    "2005": ("", "", "Jemand hält eine Kamera hoch, dahinter lachen zwei Gäste vor einer pinken Blumenwand", "Someone holding up a camera, two guests laughing behind it in front of a pink flower wall"),
    "2022": ("", "", "Zwei Männer lachen am DJ-Pult", "Two men laughing at the DJ booth"),
    "2036": ("", "", "Eine Frau fotografiert mit dem Handy, hinter ihr ein Mann mit Hut", "A woman taking a picture with her phone, a man in a hat behind her"),
    "2055": ("", "", "Schwarz-Weiß: ein Tänzer im Kopfstand, die Gäste stehen im Kreis und filmen", "Black and white: a dancer in a headstand, guests in a circle around him"),
    "2059": ("", "", "DJ mit Kopfhörern am Mischpult, dahinter die Gäste", "DJ with headphones at the mixer, guests behind him"),
    "2114": ("", "", "Nahaufnahme eines leuchtenden DJ-Mischpults", "Close-up of a glowing DJ mixer"),
    "2115": ("", "", "Zwei Frauen Arm in Arm, eine hält ein Weinglas", "Two women arm in arm, one holding a glass of wine"),
    "2116": ("", "", "Schwarz-Weiß: eine Frau lacht mitten in der tanzenden Menge", "Black and white: a woman laughing in the middle of the dancing crowd"),
    "2117": ("", "", "Ein Paar tanzt strahlend in magentafarbenem Licht", "A couple dancing and beaming in magenta light"),
    "2119": ("", "", "Eine Frau mit Fächer lacht auf der Tanzfläche", "A woman with a hand fan laughing on the dance floor"),
    "2119b": ("", "", "Schwarz-Weiß: zwei Frauen umarmen sich innig in der Menge", "Black and white: two women hugging tightly in the crowd"),
    "2207": ("", "", "Volle Tanzfläche in buntem Licht, eine Frau im weißen Kleid tanzt", "A packed dance floor in coloured light, a woman in a white dress dancing"),
    "2207b": ("", "", "Tanzende Frauen in blauem Licht", "Women dancing in blue light"),
    "2212": ("", "", "Blick über die volle Tanzfläche mit Lichtsternen und bunten Strahlen", "View across the packed dance floor with starbursts of coloured light"),
    "2217": ("", "", "Schwarz-Weiß: eine Gruppe singt ausgelassen neben dem DJ-Pult", "Black and white: a group singing along next to the DJ booth"),
    "2302": (f"{DT} auf der Bühne.", f"{DT} on stage.", f"Bühne mit Discokugel und Banner, {DT} singt, davor das Publikum", f"Stage with mirror ball and banner, {DT} singing, the crowd in front"),
    "2309": (f"James „{DT}“ Williams.", f"James “{DT}” Williams.", f"{DT} mit Mikrofon vor blauem Vorhang", f"{DT} with a microphone in front of a blue curtain"),
    "2319": ("", "", f"{DT} zeigt das Peace-Zeichen über den Köpfen des Publikums", f"{DT} giving the peace sign above the heads of the crowd"),
    "2331": ("", "", "Schwarz-Weiß: Blick von der Bühne auf jubelnde Gäste", "Black and white: view from the stage onto cheering guests"),
    "0016": (f"Nach dem Auftritt gibt {DT} Autogramme.", f"After the show {DT} signs autographs.", f"Schwarz-Weiß: {DT} gibt Autogramme, Gäste fotografieren", f"Black and white: {DT} signing autographs while guests take photos"),
    "0019": ("", "", f"Ein Gast fotografiert mit dem Handy eine Besucherin mit {DT}", f"A guest photographing a visitor with {DT} on his phone"),
    "0019b": (f"Ein Foto mit {DT}.", f"A photo with {DT}.", f"Eine Besucherin und {DT} lachen in eine Handykamera", f"A visitor and {DT} laughing into a phone camera"),
    "0057": ("", "", "Zwei DJs von hinten, davor die Tanzfläche im Licht der Discokugel", "Two DJs from behind, the dance floor in mirror-ball light beyond"),
    "0057b": ("", "", "Zwei DJs von hinten, tanzende Gäste im Licht der Discokugel", "Two DJs from behind, guests dancing in mirror-ball light"),
    "0057c": ("", "", "DJ-Pult, dahinter tanzende Gäste vor der Bühne", "DJ booth with guests dancing in front of the stage"),
    "0058": ("", "", "Zwei DJs am Pult, einer zeigt lachend auf den anderen", "Two DJs at the decks, one pointing at the other and laughing"),
    "0058b": ("", "", "Zwei DJs lachen am Pult in lila Licht", "Two DJs laughing at the decks in purple light"),
}
CH = {1: ("Ankommen", "Arriving"), 2: ("Warm-up", "Warm-up"), 3: ("Tanzfläche", "Dance floor"), 4: (f"{DT} live", f"{DT} live"), 5: ("Nach Mitternacht", "After midnight")}
ROWS = [   # die Fotos im Zeitstrahl, in der Reihenfolge ihrer Aufnahme; alle 32 stehen in der Galerie.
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
N_PHOTOS = len(IMG["photos"])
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
            f'<button class="m__pic" type="button" data-lb="{pid}" style="--ar:{ar}{pos}" aria-label="{esc("Foto vergrößern: " + alt)}" data-en-aria-label="{esc("Enlarge photo: " + alt_en)}">'
            f'{img(pid, SIZES[layout], alt, alt_en)}</button>'
            f'<figcaption><time>{tlabel(pid)}</time>' + (f"<span{en(cap_en)}>{cap}</span>" if cap else "") + '</figcaption></figure>')


def timeline():
    out, last = [], 0
    for ch, layout, items in ROWS:
        if ch != last:
            # Nur Nummer und Name: Die Uhrzeiten stehen an jedem Foto. Eine Zeitspanne am Kapitel las sich wie eine Spielzeit.
            out.append(f'<header class="chapter reveal" data-chapter="{ch}"><b{en("Chapter " + str(ch))}>Kapitel {ch}</b><h3{en(CH[ch][1])}>{CH[ch][0]}</h3></header>')
            last = ch
        only_more = all(o.get("more") for _, o in items)
        out.append(f'<div class="row row--{layout}{" row--more" if only_more else ""}">' + "".join(moment(pid, ch, layout, opt) for pid, opt in items) + "</div>")
    return "\n".join(out)


def gallery_data():
    """Die Galerie zeigt genau die Fotos aus src/images.json, also die von Kerstin ausgewählten."""
    return {"dir": "assets/img/photos/p",
            "items": [{"id": pid, "t": tlabel(pid), "de": CAP[pid][0], "en": CAP[pid][1], "ad": CAP[pid][2], "ae": CAP[pid][3], "s": m["sizes"], "w": m["w"], "h": m["h"]} for pid, m in IMG["photos"].items()]}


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


# ------------------------------------------------------------------ Neues aus der Facebook-Gruppe
MON_DE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
MON_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def dstr(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d}. {MON_DE[m - 1]} {y}", f"{d} {MON_EN[m - 1]} {y}"


V2_POST = next((p for p in NEWS["posts"] if p.get("date") == "2026-10-17"), None)          # Kerstins Beitrag vom Tag des zweiten Abends


def posts():
    """Kerstins Beiträge stehen hier wörtlich. Statt eines Porträts trägt jeder Beitrag das Zeichen von Soul meets Heide."""
    out = []
    latest = [p for p in NEWS["posts"] if p is not V2_POST][:3]          # die drei neuesten (am Handy zwei); der Beitrag vom 17. Oktober steht beim zweiten Abend
    for i, p in enumerate(latest):
        dde, den = dstr(p["date"])
        lead = i == 0 and len(p["de"]) > 80          # ein großer Kasten nur für einen Beitrag, der etwas zu sagen hat
        long_ = len(p["de"]) > 420
        body_cls = "post__body" + (" is-clamped" if long_ else "")
        more = f'<button class="post__more" type="button" aria-expanded="false"{en("Read more")}>Weiterlesen</button>' if long_ else ""
        extra = f'<a class="stat" href="{esc(p["url"])}" target="_blank" rel="noopener"{en(p["extra_en"])}>{esc(p["extra_de"])}</a>' if p.get("extra_de") else ""
        com = f'<span class="stat">{I["chat"]}<span class="num">{p["comments"]}</span><span class="sr-only"{en(" comments")}> Kommentare</span></span>' if p.get("comments") else ""
        out.append(
            f'<article class="post{" post--lead" if lead else ""} reveal" style="--d:{i % 3}">'
            f'<header class="post__head"><span class="post__ava">{icon_use("ico")}</span>'
            f'<span class="post__who"><b>Kerstin Schütte</b><span><span{en("Host")}>Gastgeberin</span> · <time datetime="{p["date"]}"{en(den)}>{dde}</time></span></span>'
            f'<span class="post__fb">{I["fb"]}</span></header>'
            f'<p class="{body_cls}"{en(p["en"])}>{esc(p["de"])}</p>{more}'
            f'<footer class="post__foot"><span class="stat">{I["heart"]}<span class="num">{p["reactions"]}</span><span class="sr-only"{en(" reactions")}> Reaktionen</span></span>{com}{extra}'
            f'<a class="post__link" href="{esc(p["url"])}" target="_blank" rel="noopener"{en("View on Facebook")}>Auf Facebook ansehen</a></footer></article>')
    return "\n".join(out)


# ------------------------------------------------------------------ Karte
def route_svg():
    hh, bw, lg, rs = (40, 58), (200, 150), (218, 214), (352, 206)
    return (f'<svg viewBox="0 0 440 290" role="img" aria-label="Lageskizze: Hamburg, Bardowick, Lüneburg und Reinstorf. Der Bus fuhr 2026 vom Heide Hotel in Reinstorf zur Event-Fabrik in Bardowick." data-en-aria-label="Sketch map: Hamburg, Bardowick, Lüneburg and Reinstorf. In 2026 the bus ran from the Heide Hotel in Reinstorf to the Event-Fabrik in Bardowick." style="--len:100">'
            f'<path class="rt-line" d="M{hh[0]},{hh[1]} C104,70 158,104 {bw[0]},{bw[1]}"/>'
            f'<path class="rt-main" pathLength="100" d="M{rs[0]},{rs[1]} C330,146 268,126 {bw[0]},{bw[1]}"/>'
            f'<circle class="pt" cx="{hh[0]}" cy="{hh[1]}" r="7"/><circle class="pt" cx="{lg[0]}" cy="{lg[1]}" r="6"/><circle class="pt" cx="{rs[0]}" cy="{rs[1]}" r="6"/>'
            f'<circle class="star" cx="{bw[0]}" cy="{bw[1]}" r="11"/><circle cx="{bw[0]}" cy="{bw[1]}" r="20" fill="none" stroke="#FD0D91" stroke-width="2" opacity=".5"/>'
            f'<text x="30" y="24">Hamburg</text><text class="sm" x="30" y="43"{en("about 45 km · 28 miles")}>rund 45 km</text>'
            f'<text class="hot" x="176" y="142" text-anchor="end">Bardowick</text><text class="sm" x="176" y="162" text-anchor="end">Event-Fabrik</text>'
            f'<text x="206" y="244" text-anchor="end">Lüneburg</text><text class="sm" x="206" y="262" text-anchor="end"{en("6 km · 4 miles")}>6 km</text>'
            f'<text x="352" y="240" text-anchor="middle">Reinstorf</text><text class="sm" x="352" y="260" text-anchor="middle">Heide Hotel</text>'
            f'<text class="sm bus" x="436" y="108" text-anchor="end"{en("Bus 2026 · about 20 km")}>Bus 2026 · rund 20 km</text>'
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
    rest = ("\u00a0" if " " not in rest else " ") + rest if rest else ""
    de = f'<span class="listen__1">„{first}</span>{rest}“'
    en_ = f'<span class="listen__1">“{first}</span>{rest}”'
    return (f'<a class="listen" href="https://www.youtube.com/results?search_query={q(query)}" target="_blank" rel="noopener"'
            f'{en(en_)}>{de}</a>')


def alink(href, de, en_, icon="ext", ext=True, attrs=""):
    t = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="link-arrow" href="{href}"{t}{attrs}><span{en(en_)}>{de}</span>{ico(icon, 16)}</a>'


def pic(pid, sizes, cls=""):
    """Ein Foto als Knopf, der die Galerie öffnet."""
    alt, alt_en = CAP[pid][2], CAP[pid][3]
    c = f' class="{cls}"' if cls else ""
    return (f'<button type="button"{c} data-lb="{pid}" aria-label="{esc("Foto vergrößern: " + alt)}" data-en-aria-label="{esc("Enlarge photo: " + alt_en)}">'
            f'{img(pid, sizes, alt, alt_en)}</button>')


FILM_DE, FILM_EN = "Aus dem Film von 2026", "From the 2026 film (translated)"
BC_FILM_DE, BC_FILM_EN = "The British Collective im Film", "The British Collective, in the film"          # wer von den drei Sängern spricht, ist nicht belegt
QUOTES = [
    # (Klasse, de, en, wer de, wer en, Übersetzung für die deutsche Seite oder None). Die Zitate stehen wörtlich, so wie sie gesagt oder geschrieben wurden.
    # Jedes Zitat steht nur einmal auf der Seite. Was im Film über den zweiten Abend gesagt wird, steht im Abschnitt „Back to Disco“.
    # Hier stehen nur Gäste der Premiere. Wer im Film von 2026 spricht, ist nicht belegt (einer der Sprecher steht kurz darauf am DJ-Pult), deshalb steht davon nichts unter den Gästestimmen.
    ("q--big", f"Was für eine Nacht voller Glück, Musik und wunderbaren Menschen. {DT} hautnah erleben – einfach unglaublich.", f"What a night, full of happiness, music and wonderful people. Seeing {DT} up close – simply incredible.", "Petra", "Petra (translated)", None),
    ("pic:2116", "", "", "", "", None),
    ("q--pink", "Eine tolle Party, mit tollen Leuten, noch tolleren DJs und einer noch viel tolleren Gastgeberin.", "A great party, with great people, even better DJs and an even better host.", "Nicole", "Nicole (translated)", None),
    ("", "Thank you Germany. You did not disappoint. We made great memories.", "Thank you Germany. You did not disappoint. We made great memories.", "Cheryl", "Cheryl", "Übersetzt: Danke, Deutschland. Ihr habt uns nicht enttäuscht. Wir nehmen großartige Erinnerungen mit."),
    ("pic:2217", "", "", "", "", None),
]


def quotes():
    out = []
    for i, (c, de, en_, w, wen, tr) in enumerate(QUOTES):
        if c.startswith("pic:"):
            pid = c[4:]
            # Fotos zwischen den Stimmen: nur auf Tablet und Rechner (auf dem Handy bleibt der Abschnitt kürzer)
            out.append(f'<figure class="q q--pic reveal" style="--d:{i % 3}">{pic(pid, "(min-width:900px) 30vw, 92vw")}</figure>')
            continue
        trl = f'<p class="q__tr" lang="de">{tr}</p>' if tr else ""
        lang = ' lang="en"' if tr else ""
        two = lambda x: "<b>{}</b><i>{}</i>".format(*x.split(" · ", 1)) if " · " in x else f"<b>{x}</b>"        # Name, darunter der Zusammenhang
        out.append(f'<blockquote class="q {c} reveal" style="--d:{i % 3}"><p{lang}{en(en_)}>{de}</p>{trl}<footer><span{en(two(wen))}>{two(w)}</span></footer></blockquote>')
    return "".join(out)


# ------------------------------------------------------------------ Kopf, Fuß, Dialoge (auch für die Rechtsseiten)
NAV = [("#ueberblick", "Überblick", "Overview"), ("#lineup", "Bisher live", "Live so far"), ("#nacht", "Fotos 2025", "Photos 2025"), ("#vol2", "Film 2026", "Film 2026"),
       ("#team", "Team", "Team"), ("#anreise", "Anreise & Hotel", "Travel & hotel"), ("#news", "Neues", "News"), ("#tickets", "Tickets", "Tickets")]
MENU = [("#ueberblick", "Überblick", "Overview"), ("#erwartet", "Was euch erwartet", "What to expect"), ("#lineup", "Bisher live", "Live so far"),
        ("#nacht", "Fotos 2025", "Photos 2025"), ("#vol2", "Film 2026", "Film 2026"), ("#stimmen", "Stimmen zur Premiere", "What guests said"), ("#team", "Kerstin & Team", "Kerstin & team"),
        ("#anreise", "Anreise & Hotel", "Travel & hotel"), ("#news", "Neues", "News"), ("#tickets", "Tickets", "Tickets"), ("#kontakt", "Kontakt", "Contact")]
LANG_BTNS = ('<div class="lang" role="group" aria-label="Sprache / Language"><button type="button" data-lang="de" aria-pressed="true" aria-label="Deutsch"><span>DE</span></button>'
             '<button type="button" data-lang="en" aria-pressed="false" aria-label="English"><span class="lang__short">EN</span><span class="lang__full">English</span></button></div>')
CALM_ICONS = f'<span class="calm-off ic">{I["pause"]}</span><span class="calm-on ic">{I["play"]}</span>'
CALM_WORDS = f'<span class="calm-off lbl"{en("Pause animations")}>Animationen anhalten</span><span class="calm-on lbl"{en("Turn animations on")}>Animationen einschalten</span>'
FILM_SRC = "assets/video/film-720.mp4"          # ohne JavaScript führen die Film-Knöpfe direkt zur Filmdatei
KERSTIN_AT = 74                                 # Sekunde im Film, kurz bevor Kerstin spricht (sie beginnt bei 1:16)


def disc_svg():
    """Die Platte von Vol. II als Abspielknopf für den Film: Rillen, pinkes Etikett mit umlaufender Schrift, in der Mitte das Dreieck."""
    rings = "".join(f'<circle r="{r}"/>' for r in range(96, 196, 7))
    return ('<svg viewBox="-200 -200 400 400" aria-hidden="true">'
            '<defs><path id="v2arc" d="M0,-63a63,63 0 1,1 -.01,0"/></defs>'
            '<circle r="198" fill="#150622"/><circle r="198" fill="none" stroke="#FBF1E4" stroke-opacity=".34" stroke-width="1.5"/>'
            f'<g fill="none" stroke="#3a2152" stroke-width="1.4">{rings}</g>'
            '<path d="M0,-198A198,198 0 0,1 140,-140L61,-61A86,86 0 0,0 0,-86Z" fill="#fff" opacity=".07"/>'
            '<path d="M0,198A198,198 0 0,1 -140,140L-61,61A86,86 0 0,0 0,86Z" fill="#fff" opacity=".05"/>'
            '<circle r="86" fill="#FD0D91"/><circle r="86" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>'
            '<text class="v2disc__txt"><textPath href="#v2arc" textLength="388" lengthAdjust="spacing"' + en("VOL. II · BACK TO DISCO · 17 OCTOBER 2026 ·") + '>VOL. II · BACK TO DISCO · 17. OKTOBER 2026 ·</textPath></text>'
            '<circle r="35" fill="#FDD174"/><path d="M-9,-14L16,0L-9,14Z" fill="#1A032C"/></svg>')


def nav_label(h, de, en_):
    """Beschriftung eines Menüpunkts. Das Line-up heißt „Bisher live“, solange für die nächste Ausgabe noch niemand feststeht."""
    if h == "#lineup":
        return f'<span data-show="tba"{en(en_)}>{de}</span><span data-show="onsale soldout">Line-up</span>'
    return f"<span{en(en_)}>{de}</span>"


def head_html(title_de, title_en, desc_de, desc_en, extra_head="", base=""):
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Soul meets Heide", "url": "https://soulmeetsheide.com/",
          "description": "Lüneburgs Soul Night: ein Abend zum Tanzen mit Soul, Funk und Disco, bei Lüneburg.", "email": MAIL, "sameAs": [FB, IG],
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
<meta property="og:title" content="Soul meets Heide · Lüneburgs Soul Night">
<meta property="og:description" content="Soul, Funk und Disco mit Live-Act und DJs, bei Lüneburg.">
<meta property="og:image" content="{SITE["url"]}assets/img/brand/og.jpg">
<meta property="og:url" content="{SITE["url"]}">{ROBOTS}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/brand/icon-small.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/brand/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="assets/img/brand/apple-touch-icon-180.png">
<link rel="alternate" type="application/rss+xml" title="Soul meets Heide: Neues" href="feed.xml">
<link rel="preload" href="assets/fonts/archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>{extra_head}
<link rel="stylesheet" href="assets/css/main.css?v={VERSION}">
<noscript><style>[data-alarm],.head__menu,.lang,[data-share],[data-print],[data-calm-toggle],[data-lb-grid-open]{{display:none!important}}.toc{{display:grid!important}}.nojs-note{{display:block!important}}</style></noscript>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{SPRITE}
<a class="skip" href="#inhalt"{en("Skip to content")}>Zum Inhalt springen</a>
'''


def header_html(home=""):
    """home = "" auf der Startseite, "./" auf den Rechtsseiten (dort ohne Skript für Bescheid-Fenster, Teilen und ruhige Ansicht)."""
    sub = bool(home)
    nav_html = "".join(f'<a href="{home}{h}">{nav_label(h, d, e)}</a>' for h, d, e in NAV)
    menu_html = "".join(f'<a href="{home}{h}">{nav_label(h, d, e)}</a>' for h, d, e in MENU)
    if sub:
        alarm = f'<a class="head__cta btn" href="./?alarm=1#tickets" data-show="tba" aria-label="{NOTIFY_DE}" data-en-aria-label="{NOTIFY_EN}">{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></a>'
        calm = extras = main_btns = menu_calm = ""
    else:
        alarm = f'<button class="head__cta btn" type="button" data-alarm data-show="tba" aria-label="{NOTIFY_DE}" data-en-aria-label="{NOTIFY_EN}">{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button>'
        # Der Schalter in der Kopfzeile zeigt nur das Zeichen; sein Name (für Screenreader und als Tooltip) nennt, was er gerade tut
        calm = f'<button class="head__calm" type="button" data-calm-toggle title="Animationen anhalten oder einschalten" data-en-title="Pause or resume animations">{CALM_ICONS}{CALM_WORDS}</button>'
        menu_calm = f'<button class="menu__calm" type="button" data-calm-toggle>{CALM_ICONS}{CALM_WORDS}</button>'
        extras = f'<a class="btn btn--ghost btn--sm" href="#story">{I["dl"]}<span{en("Pictures for your story")}>Bilder für eure Story</span></a>'
        main_btns = (f'<div class="menu__main"><button class="btn" type="button" data-alarm data-show="tba">{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button>'
                     f'<a class="btn" href="#tickets" data-show="onsale soldout">{I["ticket"]}<span>Tickets</span></a>'
                     f'<a class="btn btn--ghost" href="{FILM_SRC}" data-film>{I["play"]}<span{en("Watch the film")}>Film ansehen</span></a>'
                     f'<button class="btn btn--ghost" type="button" data-share="infos">{I["share"]}<span{en("Send the details to friends")}>Infos an Freunde schicken</span></button></div>')
    return f'''<header class="head{" is-stuck" if sub else ""}" data-on="{"paper" if sub else "night"}">
  <a class="head__logo" href="{home}#top" aria-label="Soul meets Heide, zur Startseite" data-en-aria-label="Soul meets Heide, home">{icon_use("ico")}{word_use("word")}</a>
  <nav class="head__nav" aria-label="Hauptnavigation" data-en-aria-label="Main navigation">{nav_html}</nav>
  {calm}
  {LANG_BTNS}
  {alarm}
  <a class="head__cta btn" href="{home}#tickets" data-show="onsale soldout" aria-label="Tickets">{I["ticket"]}<span>Tickets</span></a>
  <button class="head__menu" type="button" aria-label="Menü öffnen" data-en-aria-label="Open menu" aria-haspopup="dialog"><i></i><span{en("Menu")}>Menü</span></button>
</header>

<dialog class="menu" id="menu" aria-label="Menü" data-en-aria-label="Menu">
  <div class="menu__top"><a class="head__logo" href="{home}#top" aria-label="Soul meets Heide, zur Startseite" data-en-aria-label="Soul meets Heide, home">{icon_use("ico")}{word_use("word")}</a>{menu_calm}<button class="menu__close" type="button" data-close aria-label="Menü schließen" data-en-aria-label="Close menu">✕</button></div>
  <nav class="menu__list">{menu_html}</nav>
  {main_btns}
  <div class="menu__foot">
    {LANG_BTNS}
    {extras}
    <a class="btn btn--ghost btn--sm menu__soc" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook-Gruppe" data-en-aria-label="Facebook group">{I["fb"]}<span>Facebook</span></a>
    <a class="btn btn--ghost btn--sm menu__soc" href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{I["ig"]}<span>Instagram</span></a>
    <p class="menu__legal"><a href="impressum.html"{en("Legal notice")}>Impressum</a><a href="datenschutz.html"{en("Privacy")}>Datenschutz</a></p>
  </div>
</dialog>
'''


def footer_html(home=""):
    sub = bool(home)
    share = "" if sub else f'<button class="btn btn--ghost btn--sm" type="button" data-share="page">{I["share"]}<span{en("Share the link to this page")}>Link zur Seite teilen</span></button>'
    calm = "" if sub else f'<button type="button" class="foot__calm" data-calm-toggle>{CALM_WORDS}</button>'
    phone = f'<a class="foot__phone" href="tel:{PHONE_TEL}"{en(PHONE)}>{PHONE_DE}</a>' if PHONE else ""
    story = "".join(f'<a href="assets/img/brand/story-{n}.jpg" download="soul-meets-heide-story-{n}.jpg" data-story aria-label="Story-Bild {n} laden: {esc(d)}" data-en-aria-label="Download story image {n}: {esc(e)}">'
                    f'<img src="assets/img/brand/story-{n}-thumb.jpg" width="108" height="192" alt="" loading="lazy" decoding="async"></a>'
                    for n, d, e in ((1, "Logo über der Heide", "logo over the heath"), (2, "die Tanzfläche um 22:12 Uhr", "the dance floor at 22:12"), (3, "Neonschild „Let’s Dance!“", "neon sign “Let’s Dance!”")))
    return f'''<footer class="foot" data-theme="night">
  <div class="wrap">
    <div class="foot__top">
      <div class="foot__logobox"><img class="foot__logo" src="assets/img/brand/logo-primary.svg" width="1206" height="1058" alt="Soul meets Heide" loading="lazy" decoding="async"></div>
      <div>
        <p class="display foot__say"{en("See you next time!")}>Bis zum nächsten Mal!</p>
        <div class="foot__contact" id="kontakt">
          <p{en("Contact Kerstin:")}>So erreicht ihr Kerstin:</p>
          <p class="foot__reach">{phone}<a class="foot__mail" href="mailto:{MAIL}">{MAIL_WBR}</a></p>
          <div class="foot__social"><a class="btn btn--ghost btn--sm" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Facebook group")}>Facebook-Gruppe</span></a><a class="btn btn--ghost btn--sm" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a>{share}</div>
        </div>
      </div>
    </div>
    <div class="foot__story" id="story">
      <div><p class="foot__label"{en("For your story")}>Für eure Story</p><p{en("Three upright pictures for Instagram or your WhatsApp status. If you like, tag us: @soulmeetsheide")}>Drei Bilder im Hochformat für Instagram oder den WhatsApp-Status. Wenn ihr mögt, markiert uns: @soulmeetsheide</p></div>
      <div class="foot__storypics">{story}</div>
    </div>
    <div class="foot__bottom">
      <p>© 2026 Kerstin Schütte · Soul meets Heide<br><span{en("Photos: Thomas Laukat, taken at Vol. I in 2025")}>Fotos: Thomas Laukat, aufgenommen bei der Premiere 2025</span></p>
      <p{en("This site sets no cookies.")}>Diese Seite setzt keine Cookies.</p>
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
    text_de = BODY_DE.replace("\r\n", "\n")          # zum Kopieren: nur der Text, ohne Betreffzeile
    text_en = BODY_EN.replace("\r\n", "\n")
    wa_no = re.sub(r"\D", "", str(ALERT.get("whatsapp") or ""))
    wa = ""
    if wa_no:
        wa_de = "https://wa.me/" + wa_no + "?text=" + q(BODY_DE.replace("\r\n", "\n"))
        wa_en = "https://wa.me/" + wa_no + "?text=" + q(BODY_EN.replace("\r\n", "\n"))
        wa = (f'<section class="way way--wa" aria-labelledby="way-wa"><h3 id="way-wa"{en("By WhatsApp")}>Per WhatsApp</h3>'
              f'<p{en("The message to Kerstin is already written. All you have to do is send it.")}>Die Nachricht an Kerstin ist schon geschrieben. Ihr müsst sie nur noch abschicken.</p>'
              f'<a class="btn btn--line way__btn" href="{wa_de}" data-en-href="{wa_en}" target="_blank" rel="noopener">{I["chat"]}<span{en("Write on WhatsApp")}>Per WhatsApp schreiben</span></a></section>')
    call_line = (f'<span{en("Or simply call Kerstin:")}>Oder ihr ruft Kerstin einfach an:</span> <a href="tel:{PHONE_TEL}"{en(PHONE)}>{PHONE_DE}</a>' if PHONE
                 else f'<span{en("You’ll find Kerstin’s phone number in the")}>Kerstins Telefonnummer steht im</span> <a href="impressum.html"{en("legal notice")}>Impressum</a>.')
    doi = ALERT.get("doubleOptIn", True)
    fine_de = ("Ihr bekommt eine E-Mail, sobald Termin und Vorverkaufsstart feststehen. " + ("Vorher bestätigt ihr eure Adresse einmal über einen Link, den wir euch schicken. " if doi else "")
               + 'Für etwas anderes verwenden wir die Adresse nicht. <a href="datenschutz.html">Datenschutz</a>')
    fine_en = ("We’ll send you one email when we know the date and when tickets go on sale. " + ("Before that you confirm your address once, using a link we send you. " if doi else "")
               + 'We won’t use your address for anything else. <a href="datenschutz.html">Privacy</a>')
    ok_html = ((f'<b{en("One more step.")}>Ein Schritt fehlt noch.</b> <span{en("Please confirm your address using the link in the email we’ve just sent you. After that you’re on the list.")}>Bitte bestätigt eure Adresse über den Link in der E-Mail, die wir euch gerade geschickt haben. Danach steht ihr auf der Liste.</span>') if doi else
               (f'<b{en("You’re on the list.")}>Ihr steht auf der Liste.</b> <span{en("We’ll email you when we know the date and when tickets go on sale.")}>Ihr bekommt eine E-Mail, sobald Termin und Vorverkauf feststehen.</span>'))
    social = (f'<section class="way way--soc" aria-labelledby="way-soc"><h3 id="way-soc"{en("On Facebook or Instagram")}>Über Facebook oder Instagram</h3>'
              f'<p{en("Kerstin also posts the date in the Facebook group and on Instagram. If you’re on either, join the group or follow us.")}>Den Termin schreibt Kerstin auch in die Facebook-Gruppe und auf Instagram. Wenn ihr dort seid, tretet der Gruppe bei oder folgt uns.</p>'
              f'<p class="way__btns"><a class="btn btn--line way__btn" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook-Gruppe" data-en-aria-label="Facebook group">{I["fb"]}<span>Facebook</span></a>'
              f'<a class="btn btn--line way__btn" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a></p></section>')
    return f"""<dialog class="sheet" id="alarm" aria-labelledby="alarm-h">
  <div class="sheet__card">
    <div class="sheet__top"><p class="eyebrow">Vol. III</p><button class="x sheet__x" type="button" data-close aria-label="Schließen" data-en-aria-label="Close">✕</button></div>
    <h2 class="display sheet__h" id="alarm-h"{en("We’ll tell you when Vol. III is and when ticket sales start")}>Wir sagen euch, wann Vol. III ist und wann der Vorverkauf beginnt</h2>

    <form class="sheet__form" data-alarm-form hidden novalidate>
      <label for="alarm-mail"{en("Email address")}>E-Mail-Adresse</label>
      <div class="sheet__row"><input id="alarm-mail" name="email" type="email" inputmode="email" autocomplete="email" required placeholder="name@beispiel.de"></div>
      <label class="sheet__check"><input type="checkbox" name="future"><span{en("Let me know in future years too")}>Sagt mir auch in den nächsten Jahren Bescheid</span></label>
      <button class="btn btn--ink sheet__send" type="submit"><span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button>
      <p class="sheet__fine"{en(fine_en)}>{fine_de}</p>
      <p class="sheet__err" role="alert" hidden></p>
      <p class="sheet__ok2" hidden role="status">{ok_html} <span class="sheet__demo" hidden{en("(Preview: nothing was sent.)")}>(Vorschau: Es wurde nichts gesendet.)</span></p>
    </form>

    <div class="ways" data-alarm-ways>
      <section class="way way--mail" aria-labelledby="way-mail">
        <h3 id="way-mail"{en("By email")}>Per E-Mail</h3>
        <p{en('The message to Kerstin is already written, in English. All you have to do is send it. Kerstin will write back as soon as she knows when Vol. III is and when tickets go on sale. She won’t use your address for anything else and will delete it afterwards. <a href="datenschutz.html">Privacy</a>')}>Die Nachricht an Kerstin ist schon geschrieben. Ihr müsst sie nur noch abschicken. Kerstin meldet sich, sobald feststeht, wann Vol. III ist und ab wann es Tickets gibt. Eure Adresse verwendet sie für nichts anderes und löscht sie danach. <a href="datenschutz.html">Datenschutz</a></p>
        <a class="btn btn--ink way__btn" href="{mailto_de}" data-en-href="{mailto_en}" data-alarm-sent>{I["mailto"]}<span{en("Open the ready-written email")}>Fertige E-Mail öffnen</span></a>
        <p class="way__done" data-alarm-done hidden role="status"><b{en("Now just send it.")}>Jetzt nur noch abschicken.</b> <span{en("The message is waiting in your mail program. If nothing opened, look under “Other ways” below.")}>Die Nachricht wartet in eurem Mailprogramm. Falls sich nichts geöffnet hat, schaut unten unter „Andere Wege“.</span></p>
      </section>
      {wa}
    </div>
    <p class="sheet__call">{call_line}</p>
    <p class="sheet__follow"><span{en("Kerstin also posts it in the")}>Kerstin schreibt es auch in die</span> <a href="{FB}" target="_blank" rel="noopener"{en("Facebook group")}>Facebook-Gruppe</a> <span{en("and on")}>und auf</span> <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.</p>

    <details class="way__more sheet__more">
      <summary{en("Other ways: email in the browser (Gmail, Yahoo, iCloud …), calendar")}>Andere Wege: E-Mail im Browser (Gmail, GMX, WEB.DE …), Kalender</summary>
      <div class="sheet__help">
        <h4{en("Email in the browser")}>E-Mail im Browser</h4>
        <p class="way__web"><span{en("The finished message also opens in")}>Die fertige Nachricht öffnet sich auch in</span> <a href="{gmail_de}" data-en-href="{gmail_en}" target="_blank" rel="noopener" data-alarm-sent>Gmail</a> <span{en("or")}>oder</span> <a href="{outl_de}" data-en-href="{outl_en}" target="_blank" rel="noopener" data-alarm-sent>Outlook.com</a>. <span{en("With Yahoo, iCloud or any other mailbox, start a new email and paste in the address and the text:")}>Bei GMX, WEB.DE, T-Online und anderen beginnt ihr eine neue E-Mail und fügt Adresse und Text ein:</span></p>
        <p class="way__copy"><button class="btn btn--line btn--sm" type="button" data-copy="{MAIL}" data-copy-msg="Adresse kopiert." data-en-data-copy-msg="Address copied.">{I["copy"]}<span{en("Copy the address")}>Adresse kopieren</span></button><button class="btn btn--line btn--sm" type="button" data-copy="{esc(text_de)}" data-en-data-copy="{esc(text_en)}" data-copy-msg="Text kopiert. Jetzt in die E-Mail einfügen." data-en-data-copy-msg="Text copied. Now paste it into the email.">{I["copy"]}<span{en("Copy the text")}>Text kopieren</span></button></p>
        <h4{en("The date in your calendar")}>Der Termin im Kalender</h4>
        <p{en("You can subscribe to our calendar. It’s free and needs no sign-up. The date and the start of ticket sales will then appear in it by themselves. Your calendar won’t notify you, though.")}>Ihr könnt unseren Kalender abonnieren. Das kostet nichts und geht ohne Anmeldung. Termin und Vorverkaufsstart stehen dann von selbst darin. Eine Benachrichtigung schickt der Kalender allerdings nicht.</p>
        <p class="way__copy"><a class="btn btn--line btn--sm" href="{WEBCAL}" data-cal data-gcal="{GCAL}">{I["cal"]}<span{en("Subscribe to the calendar")}>Kalender abonnieren</span></a><button class="btn btn--line btn--sm" type="button" data-copy="{SITE.get("url", "")}soul-meets-heide.ics" data-copy-msg="Abo-Adresse kopiert." data-en-data-copy-msg="Subscription address copied.">{I["copy"]}<span{en("Copy the subscription address")}>Abo-Adresse kopieren</span></button></p>
        <p data-cal-android hidden{en("On Android phones this opens Google Calendar in the browser.")}>Auf Android-Handys öffnet sich Google Kalender im Browser.</p>
        <p><span{en("If nothing opens, this works in the browser:")}>Wenn sich nichts öffnet, geht es im Browser so:</span> <a href="{GCAL}" target="_blank" rel="noopener"{en("Open Google Calendar")}>Google Kalender öffnen</a>. <span{en("For Outlook, Thunderbird and others, copy the subscription address and add it to your calendar as an “internet calendar”.")}>Für Outlook, Thunderbird und andere kopiert ihr die Abo-Adresse und fügt sie im Kalender als „Internetkalender“ hinzu.</span></p>
        <p class="way__copy"><span{en("If you use a feed reader, date and ticket sales also appear in the RSS feed:")}>Wer einen Feed-Reader nutzt: Termin und Vorverkaufsstart erscheinen auch im RSS-Feed.</span> <button class="btn btn--line btn--sm" type="button" data-copy="{SITE.get("url", "")}feed.xml" data-copy-msg="Adresse des Feeds kopiert." data-en-data-copy-msg="Feed address copied.">{I["copy"]}<span{en("Copy the feed address")}>Adresse des Feeds kopieren</span></button></p>
      </div>
    </details>
  </div>
</dialog>
"""


ALLOW_SAVE = (EVENT.get("gallery") or {}).get("allowSave", False)
SAVE_HINT_DE = " Schaut ruhig nach, ob ihr auf einem Foto seid: Jedes könnt ihr dort speichern und weiterschicken." if ALLOW_SAVE else ""
SAVE_HINT_EN = " See if you can spot yourselves: you can save and share every photo there." if ALLOW_SAVE else ""
SAVE_BTN = (f'<button class="lb__save" type="button" data-lb-save>{I["dl"]}<span{en("Save this picture")}>Dieses Bild speichern</span></button>'
            if ALLOW_SAVE else "")


def dialogs():
    return f'''<dialog class="cine" id="cine" aria-label="Film von Vol. II" data-en-aria-label="Film of Vol. II">
  <div class="cine__bar"><span{en("Soul meets Heide · film of Vol. II")}>Soul meets Heide · Film von Vol. II</span><span class="cine__tools"><button class="lb__tool" type="button" data-alarm data-show="tba" aria-label="{NOTIFY_DE}" data-en-aria-label="{NOTIFY_EN}">{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button><a class="lb__tool" href="#tickets" data-close data-show="onsale" aria-label="Tickets">{I["ticket"]}<span>Tickets</span></a><button class="lb__tool" type="button" data-share="film" aria-label="Film teilen" data-en-aria-label="Share the film">{I["share"]}<span{en("Share")}>Teilen</span></button><button class="x" type="button" data-close aria-label="Film schließen" data-en-aria-label="Close film">✕</button></span></div>
  <div class="cine__stage">
    <video controls playsinline preload="none" data-xs="assets/video/film-480.mp4" data-sd="assets/video/film-720.mp4" data-hd="assets/video/film-1080.mp4">
      <track kind="subtitles" srclang="en" label="English" src="assets/video/film.en.vtt">
      <track kind="subtitles" srclang="de" label="Deutsch" src="assets/video/film.de.vtt">
    </video>
    <div class="cine__warn" hidden>
      <p{en("The film runs for 1 minute 53 and has sound. Warning: flashing lights.")}>Der Film dauert 1:53 Minuten und hat Ton. Achtung, schnelle Lichtwechsel.</p>
      <button class="btn" type="button" data-film-play>{I["play"]}<span{en("Play the film")}>Film abspielen</span></button>
    </div>
    <p class="cine__hint"><span{en("Bigger? Turn your phone sideways, or:")}>Größer? Handy quer halten oder:</span><button class="lb__tool" type="button" data-film-full>{I["full"]}<span{en("Full screen")}>Vollbild</span></button></p>
  </div>
</dialog>
<dialog class="lb" id="lb" aria-label="Fotos der Premiere 2025" data-en-aria-label="Photos of Vol. I, 2025">
  <div class="lb__bar">
    <p class="lb__title"{en("Vol. I · 2025")}>Premiere 2025</p>
    <span class="lb__count num" aria-hidden="true">1 / {N_PHOTOS}</span><span class="lb__say sr-only" aria-live="polite"></span>
    <span class="lb__tools"><button class="lb__tool" type="button" data-lb-grid aria-pressed="false" aria-label="Übersicht aller Fotos" data-en-aria-label="Overview of all photos">{I["grid"]}<span{en("All")}>Alle</span></button><button class="lb__tool" type="button" data-lb-share aria-label="Dieses Foto teilen" data-en-aria-label="Share this photo">{I["share"]}<span{en("Share")}>Teilen</span></button></span>
    <button class="x" type="button" data-close aria-label="Galerie schließen" data-en-aria-label="Close gallery">✕</button>
  </div>
  <div class="lb__stage"><img alt="" decoding="async"><button class="lb__nav lb__nav--p" type="button" aria-label="Vorheriges Foto" data-en-aria-label="Previous photo">‹</button><button class="lb__nav lb__nav--n" type="button" aria-label="Nächstes Foto" data-en-aria-label="Next photo">›</button></div>
  <div class="lb__grid" hidden></div>
  <div class="lb__foot"><p class="lb__cap"></p><p class="lb__meta"><span class="lb__credit"{en("Photo: Thomas Laukat")}>Foto: Thomas Laukat</span>{SAVE_BTN}</p><div class="lb__strip"></div></div>
</dialog>
{alarm_dialog()}
<p class="toast" role="status" aria-live="polite"></p>
<p class="preview-flag preview-flag--signup" hidden><span{en("Preview: this is how “Let me know” looks once a newsletter service is connected. Nothing is sent here.")}>Vorschau: So sieht „Sagt mir Bescheid“ aus, sobald ein Newsletter-Dienst angeschlossen ist. Hier wird nichts gesendet.</span><a href="./"{en("Back")}>Zurück</a></p>
<p class="preview-flag" hidden><span{en("Preview: this is how the page looks during ticket sales (sample data from Vol. II).")}>Vorschau: So sieht die Seite im Vorverkauf aus (Beispieldaten von Vol. II).</span><a href="./"{en("Back")}>Zurück</a></p>
'''


# ------------------------------------------------------------------ Startseite
# Foto im runden Fenster und hinter dem Film-Knopf: die Tanzfläche der Premiere. Es wechselt nicht von selbst.
# Geeignet sind nur Querformate mit vielen Leuten: Im runden Fenster ist auf dem Handy bloß die Bildmitte zu sehen,
# und das untere Viertel verdecken die Hügel. Einzelne Gesichter und Schrift werden dort angeschnitten.
SLIDE_BASE = ("2212", "50% 46%")
HERO_SIZES = "(max-aspect-ratio:4/5) 190vh, 100vw"


def slides_html():
    pid, pos = SLIDE_BASE
    m = IMG["photos"][pid]
    base = f"assets/img/photos/p{pid}"
    srcset = ", ".join(f"{base}-{w}.webp {w}w" for w in m["sizes"])
    film = ('<video class="slide slide--film" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1" '
            'data-land="assets/video/hero-loop-l.mp4" data-port="assets/video/hero-loop-p.mp4"></video>' if HERO_FILM else "")
    return (f'<img class="slide slide--base" style="--pos:{pos}" src="{base}-720.webp" srcset="{srcset}" fetchpriority="high" sizes="{HERO_SIZES}" '
            f'width="{m["w"]}" height="{m["h"]}" alt="" decoding="async">') + film


def page():
    cfg = {"event": {x: y for x, y in EVENT["event"].items() if not x.startswith("_")}, "preview": {x: y for x, y in EVENT["preview"].items() if not x.startswith("_")},
           "alert": {"endpoint": ALERT.get("endpoint"), "extraFields": ALERT.get("extraFields") or {}}, "history": {"vol2EarlyBird": EB}}
    m0 = IMG["photos"][SLIDE_BASE[0]]
    set0 = ", ".join(f"assets/img/photos/p{SLIDE_BASE[0]}-{w}.webp {w}w" for w in m0["sizes"])
    preload = f'\n<link rel="preload" as="image" href="assets/img/photos/p{SLIDE_BASE[0]}-720.webp" imagesrcset="{set0}" imagesizes="{HERO_SIZES}" type="image/webp">'
    hud_scale = "".join(f'<span style="top:{i / 7 * 100:.2f}%">{(18 + i) % 24:02d}:00</span>' for i in range(8))
    venue_links = alink(MAPS, "Google Maps", "Google Maps")
    hotel_links = (f'<a class="link-arrow" href="tel:{HOTEL_TEL}">{ico("phone", 16)}<span{en("+49 4137 8090")}>{HOTEL_TEL_SHOW}</span></a>'
                   + f'<a class="link-arrow" href="mailto:{HOTEL_MAIL}">{ico("mailto", 16)}<span>{HOTEL_MAIL}</span></a>'
                   + alink(HOTEL_URL, "Website des Hotels", "Hotel website (English)", attrs=f' data-en-href="{HOTEL_URL_EN}" data-print="heide-hotel-reinstorf.de"') + alink(MAPS_HOTEL, "Google Maps", "Google Maps"))
    team_pics = "".join(f'<figure>{pic(v, "(min-width:860px) 30vw, 92vw")}<figcaption><time>{tlabel(v)}</time>' + (f" <span{en(CAP[v][1])}>{CAP[v][0]}</span>" if CAP[v][0] else "") + '</figcaption></figure>'
                        for v in ("2059", "2114", "0057c"))

    def thumbs(ids, sizes):
        """Kleine Fotos mit Uhrzeit; ein Tipp öffnet die Galerie."""
        return "".join(f'<button type="button" data-lb="{v}" aria-label="{esc("Foto vergrößern: " + CAP[v][2])}" data-en-aria-label="{esc("Enlarge photo: " + CAP[v][3])}">'
                       f'{img(v, sizes, CAP[v][2], CAP[v][3])}<time>{tlabel(v)}</time></button>' for v in ids)
    glance_pics = thumbs(("2022", "2207b", "2319", "0058b"), "(min-width:900px) 17vw, 22vw")
    who_pics = thumbs(("2005", "2115", "2117"), "(min-width:900px) 12vw, 30vw")
    toc = "".join(f'<li><a href="{h}">{nav_label(h, d, e)}</a></li>' for h, d, e in MENU)
    stand_de, stand_en = dstr(datetime.date.today().isoformat())
    team_cfg = EVENT.get("team") or {}
    team_names = "".join(f'<li><b>{esc(m.get("role", ""))}</b><span>{esc(m.get("name", ""))}</span></li>' for m in team_cfg.get("members", []) if m.get("name"))
    film_row = f'<li><b{en("Film of Vol. II")}>Film von Vol. II</b><span>{esc(team_cfg["film"])}</span></li>' if team_cfg.get("film") else ""
    v1_djs_row = (('<div><dt' + en("On the decks") + '>Am DJ-Pult</dt><dd>' + " · ".join(f"<b>{esc(n)}</b>" for n in V1_DJS) + "</dd></div>") if V1_DJS else "")
    words = EVENT.get("words") or {}          # eigene Zeilen von Kerstin (src/event.json); solange sie fehlen, steht an der Stelle nichts
    # Was von den ersten beiden Abenden noch fehlt, steht offen in der Zeile „Offen“. Jede Angabe verschwindet dort, sobald sie in src/event.json eingetragen ist.
    gaps_de, gaps_en = [], []
    if not HIST.get("doors_de"):
        gaps_de.append("die Einlasszeiten"); gaps_en.append("the door times")
    if not REG:
        gaps_de.append("den regulären Ticketpreis"); gaps_en.append("the regular ticket price")
    if not V1_DJS:
        gaps_de.append("die Namen der DJs von 2025"); gaps_en.append("the names of the 2025 DJs")

    def listing(xs, und):
        return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {und} " + xs[-1]
    # Die Gäste des Probelesens fanden eine öffentliche Liste dessen, was nachzutragen ist, unpassend („ihr wart doch dabei“).
    # Was fehlt, steht deshalb nur in der Übergabeliste für Kerstin (README) und erscheint auf der Seite, sobald es eingetragen ist.
    gaps_html = ""
    doors_de = (" " + esc(HIST["doors_de"])) if HIST.get("doors_de") else ""
    yt_dtrain = yt("D-Train You're the One for Me", "You’re the One for Me")
    yt_junior = yt("Junior Mama Used to Say", "Mama Used to Say")
    doors_en = (" " + esc(HIST.get("doors_en") or HIST["doors_de"])) if HIST.get("doors_de") else ""

    def own_words(key, cls):
        de_, en_ = words.get(key + "_de"), words.get(key + "_en")
        if not de_:
            return ""
        return f'<blockquote class="own {cls} reveal"><p{en(esc(en_ or de_))}>{esc(de_)}</p><footer>Kerstin</footer></blockquote>'
    tix_links = f'<a class="link-arrow" href="#kartenkauf"><span{en("How to buy tickets")}>So läuft der Kartenkauf</span>{ico("down", 16)}</a>'
    phone_link = f'<a class="link-arrow" href="tel:{PHONE_TEL}">{ico("phone", 16)}<span{en(PHONE)}>{PHONE_DE}</span></a>' if PHONE else f'<a class="link-arrow" href="impressum.html"><span{en("Phone number: see legal notice")}>Telefonnummer: siehe Impressum</span>{ico("arrow", 16)}</a>'
    contact_links = phone_link + f'<a class="link-arrow" href="mailto:{MAIL}">{ico("mailto", 16)}<span>{MAIL_WBR}</span></a>'

    # Kerstins Porträt (von ihr selbst dazugegeben) steht über ihrem Abschnitt. Fehlt es, steht dort das Foto von 18:32 Uhr.
    portrait = (IMG.get("portraits") or {}).get("kerstin")
    words = EVENT.get("words") or {}
    if portrait:
        pbase = "assets/img/photos/kerstin"
        psrcset = ", ".join(f"{pbase}-{w}.webp {w}w" for w in portrait["sizes"])
        pmid = [w for w in portrait["sizes"] if w <= 640][0]
        palt_de = "Kerstin Schütte lacht in die Kamera, das Kinn auf die gefalteten Hände gestützt. Sie trägt eine rosa Bluse und eine Brille."
        palt_en = "Kerstin Schütte laughing into the camera, her chin resting on her folded hands. She is wearing a pink blouse and glasses."
        pcap_de = esc(words.get("hostPhoto_de") or "Kerstin Schütte")
        pcap_en = esc(words.get("hostPhoto_en") or words.get("hostPhoto_de") or "Kerstin Schütte")
        host_fig = (f'<figure class="host__pic host__pic--portrait reveal"><div class="host__portrait">'
                    f'<img src="{pbase}-{pmid}.webp" srcset="{psrcset}" sizes="(min-width:861px) 400px, (min-width:480px) 340px, 72vw" width="{portrait["w"]}" height="{portrait["h"]}" '
                    f'alt="{esc(palt_de)}" data-en-alt="{esc(palt_en)}" loading="lazy" decoding="async"></div>'
                    f'<figcaption class="host__cap host__cap--name"><span{en(pcap_en)}>{pcap_de}</span></figcaption></figure>')
    else:
        host_fig = (f'<figure class="host__pic reveal"><div class="frame">{pic("1832", "(min-width:860px) 38vw, 88vw")}</div>'
                    f'<figcaption class="host__cap"><time>18:32</time> <span{en(HOST_CAP_EN)}>{HOST_CAP_DE}</span></figcaption></figure>')

    def said_play(at, label):
        return (f'<a class="v2said__play" href="{FILM_SRC}#t={at}" data-film data-film-at="{at}">{I["play"]}'
                f'<span{en("Watch this moment · " + label)}>Diese Stelle ansehen · {label}</span></a>')
    v2post = ""
    if V2_POST:
        v2post = (f'<figure class="v2post reveal"><figcaption{en("On the day itself Kerstin wrote in the Facebook group:")}>Am Tag selbst schrieb Kerstin in die Facebook-Gruppe:</figcaption>'
                  f'<blockquote{en(V2_POST["en"])}>{esc(V2_POST["de"])}</blockquote>'
                  f'<p class="v2post__src"><a href="{esc(V2_POST["url"])}" target="_blank" rel="noopener"{en("See the post on Facebook")}>Beitrag auf Facebook ansehen</a></p></figure>')

    def faq(q_de, q_en, a_de, a_en):
        return f'<div class="is-open"><dt><button type="button" data-faq{en(q_en)}>{q_de}</button></dt><dd{en(a_en)}>{a_de}</dd></div>'

    def trow(key, de, en_, body, body_en):
        return (f'<details class="trv trv--{key}" data-trv open><summary><span{en(en_)}>{de}</span></summary>'
                f'<div class="trv__body"{en(body_en)}>{body}</div></details>')
    ext = ' target="_blank" rel="noopener"'
    # Parken: der Satz aus src/event.json; solange er fehlt, steht ehrlich da, wen man fragen kann (auch im Vorverkauf)
    ask_de = (f' Wer es vorher wissen will, <a href="tel:{PHONE_TEL}">ruft Kerstin an</a>.' if PHONE else "")
    ask_en = (f' If you need to know beforehand, <a href="tel:{PHONE_TEL}">call Kerstin</a>.' if PHONE else "")
    park_de = f"<li><b>Parken:</b> {esc(PARK_DE)}</li>" if PARK_DE else "<li><b>Parken:</b> Wo man 2026 an der Event-Fabrik parken konnte, tragen wir hier nach.</li>"
    park_en = f"<li><b>Parking:</b> {esc(PARK_EN or PARK_DE)}</li>" if PARK_DE else "<li><b>Parking:</b> we’ll add here where people parked at the Event-Fabrik in 2026.</li>"
    travel_rows = (f'<p class="travel__intro"{en("This is how to get to Bardowick, where Vol. II took place. Vol. I in 2025 was in Embsen near Lüneburg.")}>So kommt man nach Bardowick, wo Vol. II war. Die Premiere 2025 war in Embsen bei Lüneburg.</p>'
        '<div class="travel">'
        + trow("car", "Mit dem Auto", "By car",
               '<ul class="trv__list">'
               "<li><b>Fürs Navi:</b> Viti-Furth 2, 21357 Bardowick</li>"
               "<li><b>Aus Lüneburg:</b> Bardowick ist der Nachbarort, 6 km entfernt.</li>"
               "<li><b>Aus Hamburg:</b> über die A 39 bis zur Abfahrt Handorf oder Lüneburg-Nord, das sind rund 45 km.</li>"
               "<li><b>Aus Köln, dem Ruhrgebiet und Bremen:</b> auf der A 1 bis zum Maschener Kreuz, dann auf der A 39 bis zur Abfahrt Handorf oder Lüneburg-Nord.</li>"
               "<li><b>Aus Hannover und dem Süden:</b> auf der A 7 bis zum Maschener Kreuz, dann auf der A 39 bis zur Abfahrt Handorf oder Lüneburg-Nord.</li>"
               "<li><b>Aus Flensburg, Kiel und Lübeck:</b> über Hamburg zum Maschener Kreuz, dann auf der A 39 bis zur Abfahrt Handorf oder Lüneburg-Nord.</li>"
               "<li><b>Aus Uelzen und Braunschweig:</b> über die B 4.</li>"
               "<li><b>Aus Berlin und Dresden:</b> über die A 24 und dann über Lauenburg (B 209).</li>"
               + park_de +
               "</ul>",
               '<ul class="trv__list">'
               "<li><b>For your sat nav:</b> Viti-Furth 2, 21357 Bardowick</li>"
               "<li><b>From Lüneburg:</b> Bardowick is the next village, 6 km (4 miles) away.</li>"
               "<li><b>From Hamburg:</b> take the A 39 motorway to the Handorf or Lüneburg-Nord exit, about 45 km (28 miles).</li>"
               "<li><b>From Cologne, the Ruhr and Bremen:</b> the A 1 to the Maschener Kreuz junction, then the A 39 to the Handorf or Lüneburg-Nord exit.</li>"
               "<li><b>From Hanover and the south:</b> the A 7 to the Maschener Kreuz, then the A 39 to the Handorf or Lüneburg-Nord exit.</li>"
               "<li><b>From Flensburg, Kiel and Lübeck:</b> via Hamburg to the Maschener Kreuz, then the A 39 to the Handorf or Lüneburg-Nord exit.</li>"
               "<li><b>From Uelzen and Braunschweig:</b> the B 4.</li>"
               "<li><b>From Berlin and Dresden:</b> the A 24, then via Lauenburg (B 209).</li>"
               + park_en +
               "</ul>")
        + trow("train", "Mit der Bahn", "By train",
               '<ul class="trv__list">'
               "<li><b>Aus Hamburg:</b> mit der Regionalbahn RB 31 ohne Umsteigen bis Bardowick, das ist die Station vor Lüneburg. Der Regionalexpress braucht von Hamburg Hbf gut 30 Minuten bis Lüneburg.</li>"
               "<li><b>Aus Hannover und dem Süden:</b> mit dem ICE in rund einer Stunde nach Lüneburg.</li>"
               "<li><b>Vom Bahnhof Bardowick:</b> rund 2,5 km bis zur Event-Fabrik, zu Fuß etwa eine halbe Stunde.</li>"
               "<li><b>Vom Bahnhof Lüneburg:</b> 6 km bis zur Event-Fabrik, am einfachsten mit dem Taxi.</li>"
               "</ul>",
               '<ul class="trv__list">'
               "<li><b>From Hamburg:</b> the regional train RB 31 runs to Bardowick without a change; it is the stop before Lüneburg. The regional express from Hamburg Hauptbahnhof (the main station) takes a good 30 minutes to Lüneburg.</li>"
               "<li><b>From Hanover and the south:</b> the ICE takes about an hour to Lüneburg.</li>"
               "<li><b>From Bardowick station:</b> about 2.5 km (1.5 miles) to the Event-Fabrik, roughly half an hour on foot.</li>"
               "<li><b>From Lüneburg station:</b> 6 km (4 miles) to the Event-Fabrik, easiest by taxi.</li>"
               "</ul>")
        + trow("plane", "Mit dem Flugzeug", "By plane",
               "Der nächste Flughafen ist Hamburg (HAM). Von dort fährt die S-Bahn S1 in rund 25 Minuten zum Hauptbahnhof, und der Regionalexpress braucht dann gut 30 Minuten bis Lüneburg. Für das letzte Stück nehmt ihr am Bahnhof ein Taxi.",
               f'The nearest airport is Hamburg (HAM). From there the S-Bahn (suburban train) line S1 takes about 25 minutes to Hamburg Hauptbahnhof, the main station, and the regional express then takes a good 30 minutes to Lüneburg. For the last stretch, take a taxi at the station. Train times in English: <a href="{BAHN_EN}" target="_blank" rel="noopener">int.bahn.de</a>.')
        + trow("hotel", "Zum Heide Hotel", "To the Heide Hotel",
               f'Fürs Navi: Alte Schulstraße 6, 21400 Reinstorf. Vom Bahnhof Lüneburg sind es gut zehn Kilometer, am einfachsten ist ein Taxi. <a class="no-print" href="{TAXI}"{ext}>Taxi in Lüneburg suchen (Google Maps)</a>',
               f'For your sat nav: Alte Schulstraße 6, 21400 Reinstorf. It’s a good ten kilometres (six miles) from Lüneburg station; a taxi is easiest. <a class="no-print" href="{TAXI}" target="_blank" rel="noopener">Find a taxi in Lüneburg (Google Maps)</a>')
        + trow("other", "Ohne Zimmer im Heide Hotel", "Not staying at the Heide Hotel",
               f'Lüneburg hat viele Hotels und liegt 6 km von der Event-Fabrik entfernt. Hin kommt ihr mit dem Taxi oder mit der RB 31, die eine Station bis Bardowick fährt. Vom Bahnhof Bardowick sind es dann noch rund 2,5 km<span class="no-print"> (<a href="{MAPS_WALK}"{ext}>Fußweg bei Google Maps</a>)</span>. Für ein Frühstück vor der Heimfahrt findet ihr in Lüneburg Cafés am Stintmarkt und Am Sande.',
               f'Lüneburg has plenty of hotels and is 6 km (4 miles) from the Event-Fabrik. You can get there by taxi, or on the RB 31, which goes one stop to Bardowick. From Bardowick station it’s another 2.5 km or so<span class="no-print"> (<a href="{MAPS_WALK}" target="_blank" rel="noopener">walking route on Google Maps</a>)</span>. For breakfast before you head home, Lüneburg has cafés at the Stintmarkt and on the square Am Sande.')
        + trow("night", "Nachts zurück", "Getting back at night",
               '<p>Der Bus fuhr 2026 nur zum Heide Hotel zurück. Für alle anderen:</p>'
               '<ul class="trv__list">'
               "<li><b>Nach Hamburg:</b> mit der RB 31 ab Bahnhof Bardowick. In den Nächten auf Samstag und Sonntag fährt sie um 1:40, 2:40 und 3:36 Uhr und braucht rund 40 Minuten bis Hamburg Hbf.</li>"
               "<li><b>Nach Lüneburg:</b> mit der RB 31 um 1:17, 2:17 und 3:17 Uhr (7 Minuten) oder mit dem Taxi.</li>"
               "<li><b>Zum Bahnhof Bardowick:</b> rund 2,5 km von der Event-Fabrik, zu Fuß etwa eine halbe Stunde.</li>"
               f'<li><b>Taxi und Mitfahren:</b> Ein Taxi bestellt ihr am besten vor<span class="no-print"> (<a href="{TAXI}"{ext}>Taxi in Lüneburg suchen</a>)</span>. Nach einer Mitfahrgelegenheit könnt ihr in der Facebook-Gruppe fragen.</li>'
               "</ul>"
               f'<p class="trv__note">Zugzeiten nach dem Fahrplan ab 13. Dezember 2026. Schaut vor dem Abend auf <a href="https://www.bahn.de/"{ext}>bahn.de</a> nach, ob sie noch stimmen.</p>',
               '<p>In 2026 the bus only went back to the Heide Hotel. For everyone else:</p>'
               '<ul class="trv__list">'
               "<li><b>To Hamburg:</b> the RB 31 from Bardowick station. In the nights leading into Saturday and Sunday it leaves at 1:40, 2:40 and 3:36 am and takes about 40 minutes to Hamburg Hauptbahnhof.</li>"
               "<li><b>To Lüneburg:</b> the RB 31 at 1:17, 2:17 and 3:17 am (7 minutes), or a taxi.</li>"
               "<li><b>To Bardowick station:</b> about 2.5 km (1.5 miles) from the Event-Fabrik, roughly half an hour on foot.</li>"
               f'<li><b>Taxis and lifts:</b> it’s best to book a taxi in advance<span class="no-print"> (<a href="{TAXI}" target="_blank" rel="noopener">find a taxi in Lüneburg</a>)</span>. You can ask for a lift in the Facebook group.</li>'
               "</ul>"
               f'<p class="trv__note">Train times from the timetable valid from 13 December 2026. Check <a href="{BAHN_EN}" target="_blank" rel="noopener">int.bahn.de</a> before the night to see whether they still hold.</p>')
        + "</div>")
    help_line = (f'<a href="tel:{PHONE_TEL}"{en(PHONE)}>{PHONE_DE}</a> · ' if PHONE else "") + f'<a class="nowrap" href="mailto:{MAIL}">{MAIL}</a>'
    film_btn_label = 'aria-label="Film abspielen, 1 Minute 53, mit Ton" data-en-aria-label="Play the film, 1 minute 53, with sound"'
    film_block = (f'<p class="eyebrow"{en("Film · Vol. II · 2026")}>Film · Vol. II · 2026</p>'
                  '<h2 class="display film__title"{hid}' + en("The film") + '>Der Film</h2>'
                  f'<a class="film__play" href="{FILM_SRC}" data-film {film_btn_label}>{I["play"]}</a>'
                  f'<p class="film__meta"><span{en("1:53 · with sound · English subtitles · flashing lights")}>1:53 · mit Ton · schnelle Lichtwechsel</span><span class="film__mb"{en(f" · {FILM_MB} MB")}> · {FILM_MB} MB</span></p>')
    film_bg = f'<p class="film__bg"{en("In the background: a photo from Vol. I in 2025.")}>Im Hintergrund: ein Foto von der Premiere 2025.</p>'
    S = [head_html("Soul meets Heide · Lüneburgs Soul Night", "Soul meets Heide · Lüneburg’s Soul Night",
                   f"Soul meets Heide ist ein Abend zum Tanzen bei Lüneburg, mit Soul, Funk und Disco. Live waren bisher {DT} und The British Collective da. Hier stehen die Fotos der Premiere, der Film vom zweiten Abend und alles zu Anreise und Tickets.",
                   f"Soul meets Heide is a night of dancing to soul, funk and disco near Lüneburg, south-east of Hamburg. {DT} and The British Collective have played live so far. Here you’ll find the photos of the first night, the film of the second, and everything on travel and tickets.",
                   extra_head=preload)]
    A = S.append
    A('<canvas class="flecks" aria-hidden="true"></canvas>\n')
    A(header_html())
    A(f'''
<main id="inhalt">
<p class="print-only"{en("Soul meets Heide · " + SITE["url"].replace("https://", "").rstrip("/") + " · last updated " + stand_en)}>Soul meets Heide · {SITE["url"].replace("https://", "").rstrip("/")} · Stand: {stand_de}</p>
<!-- ============ HERO: Dämmerung über der Heide ============ -->
<section class="hero" id="top" data-theme="night" aria-label="Soul meets Heide">
  <div class="hero__stage">
    <div class="hero__sky"></div>
    <div class="hero__stars" aria-hidden="true">{stars()}</div>
    <div class="hero__glow"></div>
    {rays_svg()}
    <div class="hero__portal" aria-hidden="true">{slides_html()}</div>
    <div class="hero__record">{record_svg()}</div>
    <div class="hero__hills">{HILLS}<div class="ground"></div></div>

    <div class="hero__content">
      <h1 class="hero__title"><span class="sr-only">Soul meets Heide</span>{hero_word()}</h1>
      <p class="hero__sub"{en('<b>Lüneburg’s Soul Night.</b> <span class="more">Soul, funk and disco with a live act and DJs, near Hamburg in northern Germany.</span>')}><b>Lüneburgs Soul Night.</b> <span class="more">Soul, Funk und Disco mit Live-Act und DJs.</span></p>
      <p class="hero__live" data-show="tba"{en(f'<span class="yr">Live in 2025: <b>{DT}</b></span><span class="sep"> · </span><span class="yr">2026: <b>The British Collective</b></span><span class="feat"> with Omar, Junior and Don{NB}E</span>')}><span class="yr">Live 2025: <b>{DT}</b></span><span class="sep"> · </span><span class="yr">2026: <b>The British Collective</b></span><span class="feat"> mit Omar, Junior und Don{NB}E</span></p>
      <p class="hero__live" data-show="onsale soldout">Live: <b data-bind="live-full"></b></p>
      <div class="hero__row">
        <a class="hero__status" href="#ueberblick" data-show="tba" aria-label="Vol. III hat noch keinen Termin. Zum Überblick" data-en-aria-label="Vol. III has no date yet. Go to the overview"><span{en("Vol. III · no date yet")}>Vol. III · noch kein Termin</span>{ico("down", 15)}</a>
        <a class="hero__status" href="#ueberblick" data-show="onsale soldout"><span><span data-bind="edition"></span> · <span data-bind="date-short"></span> · <span data-bind="venue"></span></span>{ico("down", 15)}</a>
        <button class="hero__calm" type="button" data-calm-toggle>{CALM_ICONS}{CALM_WORDS}</button>
      </div>
      <div class="hero__ctas">
        <a class="btn" href="#tickets" data-show="onsale">{I["ticket"]}<span data-bind="tix-cta">Tickets kaufen</span></a>
        <a class="btn" href="{FILM_SRC}" data-film data-show="tba soldout">{I["play"]}<span{en('Watch the film<span class="opt"><i> · </i>1:53, with sound</span>')}>Film ansehen<span class="opt"><i> · </i>1:53, mit Ton</span></span></a>
        <a class="btn btn--ghost" href="{FILM_SRC}" data-film data-show="onsale">{I["play"]}<span{en("Watch the film")}>Film ansehen</span></a>
        <button class="btn btn--ghost" type="button" data-alarm data-show="tba">{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button>
      </div>
    </div>

    <div class="film" aria-hidden="true" inert>
      <div class="film__inner">
        {film_block.replace("{hid}", "")}
        <p class="film__links"><button class="link-arrow film__share" type="button" data-share="film">{ico("share", 16)}<span{en("Send the film to friends")}>Film an Freunde schicken</span></button></p>
        {film_bg}
      </div>
    </div>
  </div>
  <span class="anchor-film" id="film"></span>
</section>

<!-- Film ohne Scroll-Animation (ruhige Ansicht und ohne JavaScript) -->
<section class="filmstatic" data-theme="night" aria-labelledby="h-filmstatic">
  {img("2212", "100vw", "", "")}
  <div class="film__inner">
    {film_block.replace("{hid}", ' id="h-filmstatic"')}
    <p class="film__links"><button class="link-arrow film__share" type="button" data-share="film">{ico("share", 16)}<span{en("Send the film to friends")}>Film an Freunde schicken</span></button></p>
    {film_bg}
  </div>
</section>

<!-- ============ AUF EINEN BLICK ============ -->
<section class="glance" id="ueberblick" data-theme="night" aria-labelledby="h-glance">
  <div class="wrap glance__grid">
    <div class="glance__now">
      <p class="eyebrow reveal"><span{en("Overview")}>Überblick</span> <span class="stand"{en("last updated " + stand_en)}>Stand: {stand_de}</span></p>
      <h2 class="display glance__h reveal" id="h-glance" data-show="tba"{en("Vol. III has no date yet")}>Vol. III hat noch keinen Termin</h2>
      <h2 class="display glance__h reveal" data-show="onsale soldout"><span data-bind="edition"></span>: <em data-bind="date-long"></em></h2>
      <p class="glance__p reveal" data-show="tba"{en("We want to do a third one. When and where isn’t decided yet.")}>Wir wollen ein drittes Mal feiern. Wann und wo, steht noch nicht fest.</p>
      <figure class="glance__host reveal" data-show="tba"><blockquote{en("“And here’s to next time: Soul meets Heide 3!”")}>„Und fürs nächste Mal: Soul meets Heide 3 – auf!“</blockquote>
        <figcaption><span{en("Kerstin’s toast in the film of the second night")}>Kerstins Trinkspruch im Film vom zweiten Abend</span> <a class="glance__hostplay" href="{FILM_SRC}#t=90" data-film data-film-at="90">{I["play"]}<span{en("Watch this moment · 1:30")}>Diese Stelle ansehen · 1:30</span></a></figcaption></figure>
      <p class="glance__p reveal" data-show="onsale soldout"><span data-bind="venue"></span>, <span data-bind="city"></span>. <span data-show="onsale"{en("Tickets are on sale now. So far they’ve only been sold in advance, never on the door.")}>Der Vorverkauf läuft. Tickets gab es bisher nur vorab und nie an der Abendkasse.</span></p>
      <div class="glance__pics reveal" aria-label="Fotos von der Premiere 2025" data-en-aria-label="Photos from Vol. I, 2025"><p class="glance__picslabel"><span{en("Photos from Vol. I, 2025")}>Fotos von der Premiere 2025</span> <button class="glance__all" type="button" data-lb="1816" data-lb-grid-open{en(f"See all {N_PHOTOS} photos")}>Alle {N_PHOTOS} Fotos ansehen</button></p>{glance_pics}</div>
      <div class="glance__btns reveal">
        <button class="btn" type="button" data-alarm data-show="tba">{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button>
        <a class="btn" href="#tickets" data-show="onsale">{I["ticket"]}<span{en("Buy tickets")}>Tickets kaufen</span></a>
        <a class="btn btn--ghost" href="#anreise">{I["down"]}<span{en("Travel, hotel and bus")}>Anreise, Hotel und Bus</span></a>
        <button class="btn btn--ghost" type="button" data-share="infos">{I["share"]}<span{en("Send the details to friends")}>Infos an Freunde schicken</span></button>
      </div>
      <p class="nojs-note">Ohne JavaScript funktionieren das Menü, die Sprachwahl und „Sagt mir Bescheid“ nicht. Schreibt Kerstin dann einfach eine E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
    </div>
    <dl class="glance__facts reveal">
      <div><dt{en("What")}>Was</dt><dd{en("A night of dancing, with DJs and a live act. Never been before? Just come along.")}>Ein Abend zum Tanzen, mit DJs und einem Live-Act. Ihr wart noch nie dabei? Kommt einfach.</dd></div>
      <div data-show="tba"><dt{en("Not decided yet")}>Noch offen</dt><dd><span{en("For Vol. III: date, venue, times, live act, prices, hotel, bus and parking. Please don’t book anything yet.")}>Für Vol. III: Termin, Ort, Uhrzeiten, Live-Act, Preise, Hotel, Bus und Parken. Bucht bitte noch nichts.</span> <span class="no-print"{en("As soon as we know more, you’ll find it here.")}>Sobald wir mehr wissen, steht es hier.</span><span class="print-inline"{en(f"The latest is always on {SITE_SHORT}.")}>Den aktuellen Stand findet ihr auf {SITE_SHORT}.</span>{gaps_html}</dd></div>
      <div data-show="tba"><dt{en("Live so far")}>Bisher live</dt><dd{en(f"<b>{DT}</b> in 2025, <b>The British Collective</b> with Omar, Junior and Don{NB}E in 2026")}><b>{DT}</b> 2025, <b>The British Collective</b> mit Omar, Junior und Don{NB}E 2026</dd></div>
      <div data-show="onsale soldout"><dt>Live</dt><dd><b data-bind="live-full"></b></dd></div>
      <div data-show="tba"><dt{en("When")}>Wann</dt><dd{en("Twice so far, both times in October: on Friday 3 October 2025 and on Saturday 17 October 2026." + doors_en)}>Bisher zweimal im Oktober: am Freitag, 3. Oktober 2025, und am Samstag, 17. Oktober 2026.{doors_de}</dd></div>
      <div data-show="tba"><dt{en("Where")}>Wo</dt><dd{en("In 2026 at the Event-Fabrik in Bardowick, 6 km (4 miles) from Lüneburg and about 45 km (28 miles) from Hamburg.")}>2026 in der Event-Fabrik Bardowick, 6 km vor Lüneburg und rund 45 km von Hamburg.</dd></div>
      <div data-show="onsale soldout"><dt{en("Where")}>Wo</dt><dd><span data-bind="venue"></span>, <span data-bind="city"></span></dd></div>
      <div data-show="tba"><dt>Tickets</dt><dd><span{en("So far only in advance, through Eventim Light, never on the door." + PRICE_EN)}>Bisher nur im Vorverkauf über Eventim Light, nie an der Abendkasse.{PRICE_DE}</span> <a class="glance__more" href="#kartenkauf"{en("How to buy tickets")}>So läuft der Kartenkauf</a></dd></div>
      <div data-show="onsale soldout"><dt>Tickets</dt><dd><b class="glance__price" data-bind="price"></b><span{en("In advance only, through Eventim Light.")}>Nur im Vorverkauf über Eventim Light.</span></dd></div>
      <div data-show="onsale soldout" data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div>
      <div><dt{en("Hotel &amp; bus")}>Hotel &amp; Bus</dt><dd{en("In 2026 our hotel was the Heide Hotel Reinstorf (guests quoted “Soul meets Heide” when booking). A bus went from there to the party at 8 pm and back at 2 am; a return ticket was €10.")}>2026 war das Heide Hotel Reinstorf unser Hotel (Stichwort „Soul meets Heide“). Von dort fuhr um 20 Uhr ein Bus zur Party und um 2 Uhr zurück, für 10 € pro Person.</dd></div>
      <div><dt{en("Contact")}>Kontakt</dt><dd><span{en("Kerstin Schütte:")}>Kerstin Schütte:</span> {help_line}</dd></div>
    </dl>
  </div>
  <nav class="wrap toc reveal" aria-label="Auf dieser Seite" data-en-aria-label="On this page">
    <p class="toc__label"{en("On this page")}>Auf dieser Seite</p>
    <ol>{toc}<li class="toc__x"><button class="btn btn--ghost btn--sm toc__print" type="button" data-print>{I["print"]}<span{en("Print the essentials")}>Das Wichtigste drucken</span></button></li></ol>
  </nav>
</section>

<!-- ============ WAS EUCH ERWARTET ============ -->
<section class="expect" id="erwartet" data-theme="night" aria-labelledby="h-expect">
  <div class="wrap">
    <div class="expect__grid">
      <div class="expect__text">
        <h2 class="eyebrow reveal" id="h-expect"{en("What to expect")}>Was euch erwartet</h2>
        <figure class="expect__punch reveal">
          <blockquote><p class="display manifest__punch"><span{en("“That night has taken root")}>„Dieser Abend hat sich</span><span class="b"{en("in our minds.")}>in unsere Köpfe gepflanzt.</span></p><p class="manifest__more"{en("We’re sure we’ll still remember it when we celebrate the 10th anniversary together.”")}>Wir werden uns sicher noch daran erinnern, wenn wir das 10. Jubiläum gemeinsam feiern.“</p></blockquote>
          <figcaption class="manifest__cite"{en("Guido, after Vol. I in 2025 (translated)")}>Guido nach der Premiere 2025</figcaption>
        </figure>
        <p class="lede reveal"{en(f"In 2025 the DJs got things going, {DT} came on just after eleven, and at nearly one in the morning people were still dancing. “Heide” is German for heath: Lüneburg lies on the edge of the Lüneburg Heath.")}>Bei der Premiere legten erst DJs auf, kurz nach elf stand {DT} auf der Bühne, und kurz vor eins wurde immer noch getanzt.</p>
      </div>
      <figure class="expect__pic reveal">
        {pic("2207", "(min-width:900px) 75vw, 172vw")}
        <figcaption><time>22:07</time><span{en("at Vol. I in 2025")}>bei der Premiere 2025</span></figcaption>
      </figure>
      <dl class="faq reveal">
        {faq("Party oder Konzert?", "Party or concert?", "Beides. Es ist eine Party mit DJs, und am späten Abend gibt es einen Live-Auftritt.", "Both. It’s a party with DJs, and late in the evening there’s a live show.")}
        {faq("Wer kommt?", "Who comes?",
              f'Zur Premiere kamen Paare, Freundinnen und größere Runden, viele über vierzig. So sah das aus: <span class="faq__pics">{who_pics}</span>',
              f'Couples, friends and bigger groups came in 2025, many of them over forty. This is what it looked like: <span class="faq__pics">{who_pics}</span>')}
        {faq("Muss man sich mit Soul auskennen?", "Do you need to know your soul?",
              f'Nein. Die DJs spielen Soul, Funk und Disco zum Tanzen. Zum Reinhören bei YouTube: {yt_dtrain} von {DT} und {yt_junior} von Junior.',
              f'No. The DJs play soul, funk and disco for dancing. Have a listen on YouTube first: {yt_dtrain} by {DT} and {yt_junior} by Junior.')}
        {faq("Was zieht man an?", "What do people wear?", "Etwas, worin ihr tanzen könnt. Bei der Premiere kamen manche im Kleid, andere in Lederjacke oder mit Hut und Mantel.", "Something you can dance in. In 2025 people wore anything from a dress to a leather jacket.")}
        {faq("Gibt es etwas zu essen?", "Is there food?", "Beim zweiten Abend gab es Maultaschen aus der großen Pfanne.", "At Vol. II there were Maultaschen, a filled pasta from southern Germany, fresh from a big pan.")}
        {faq("Kann man allein kommen?", "Can you come on your own?", f'Ja. Wer vorher schon Leute kennenlernen möchte, schaut in die <a href="{FB}" target="_blank" rel="noopener">Facebook-Gruppe</a> oder <a href="mailto:{MAIL}">schreibt an Kerstin</a>.', f'Yes. If you’d like to meet people beforehand, have a look at the <a href="{FB}" target="_blank" rel="noopener">Facebook group</a> or <a href="mailto:{MAIL}">write to Kerstin</a>.')}
        {faq("Wird fotografiert?", "Are photos taken?", f'Ja, an den Abenden wird fotografiert und gefilmt. Wenn ihr hier auf einem Foto zu sehen seid und das nicht möchtet, <a href="mailto:{MAIL}">schreibt an Kerstin</a>. Wir nehmen es dann von der Seite.', f'Yes, photos and film are taken on these nights. If you’re in a photo here and would rather not be, <a href="mailto:{MAIL}">write to Kerstin</a> and we’ll take it off the site.')}
      </dl>
    </div>
  </div>
</section>

<!-- ============ LINE-UP ============ -->
<section class="lineup" id="lineup" data-theme="night" aria-labelledby="h-lineup">
  <div class="wrap">
    <header class="sec__head">
      <h2 class="display h2 reveal" id="h-lineup" data-show="tba"{en("Live so far")}>Bisher live</h2>
      <h2 class="display h2 reveal" data-show="onsale soldout"{en("Who’s playing, and who has played before")}>Wer spielt und wer schon da war</h2>
    </header>
    <div class="eds">
      <article class="ed reveal">
        <div class="sleeve"><div class="sleeve__art"><div class="sleeve__disc" style="--lab:#2B3FE0"></div>
          <div class="sleeve__cover" style="--pos:30% 50%">{img("2309", "(min-width:760px) 640px, 150vw", CAP["2309"][2], CAP["2309"][3])}<button class="sleeve__zoom" type="button" data-lb="2309" aria-label="{esc("Foto vergrößern: " + CAP["2309"][2])}" data-en-aria-label="{esc("Enlarge photo: " + CAP["2309"][3])}"></button>
            <p class="sleeve__cat"><span>SMH-001</span><span>2025</span></p>
            <p class="sleeve__title"><small{en("Vol. I · premiere")}>Vol. I · Premiere</small>{DT}</p>
          </div><span class="sticker"{en("Sold out")}>Ausverkauft</span></div></div>
        <div class="ed__body">
          <p class="ed__cat"{en("3 October 2025 · Embsen near Lüneburg")}>3. Oktober 2025 · Embsen bei Lüneburg</p>
          <h3 class="ed__act">{DT}</h3>
          <p class="ed__bio"{en(f"James “{DT}” Williams comes from Brooklyn. With Hubert Eaves III he made records for Prelude Records in the early eighties. That’s boogie: synth-heavy funk from the years after the disco boom. After his show in 2025 he was still signing autographs past midnight.")}>James „{DT}“ Williams kommt aus Brooklyn. Mit Hubert Eaves III nahm er Anfang der Achtziger Platten für Prelude Records auf. Das ist Boogie: Funk mit viel Synthesizer aus den Jahren nach der Disco-Welle. Nach seinem Auftritt bei der Premiere gab er bis nach Mitternacht Autogramme.</p>
          <dl class="ed__dl">
            <div><dt{en("Listen on YouTube")}>Bei YouTube reinhören</dt><dd>{yt("D-Train You're the One for Me", "You’re the One for Me")} (1981) · {yt("D-Train Keep On", "Keep On")} (1982) · {yt("D-Train Music 1983", "Music")} (1983)</dd></div>
            {v1_djs_row}
          </dl>
          <div class="ed__links"><a class="link-arrow" href="#nacht"><span{en("See the photos from 2025")}>Zu den Fotos des Abends</span>{ico("arrow")}</a></div>
        </div>
      </article>
      <article class="ed reveal">
        <div class="sleeve sleeve--type"><div class="sleeve__art"><div class="sleeve__disc" style="--lab:#FD0D91"></div>
          <div class="sleeve__cover">
            <p class="sleeve__cat"><span>SMH-002</span><span>2026</span></p>
            <p class="sleeve__names" aria-hidden="true"><span>Omar</span><span>Junior</span><span>Don{NB}E</span></p>
            <p class="sleeve__title"><small>Vol. II · Back to Disco</small>The British Collective</p>
          </div></div></div>
        <div class="ed__body">
          <p class="ed__cat"{en("17 October 2026 · Event-Fabrik Bardowick")}>17. Oktober 2026 · Event-Fabrik Bardowick</p>
          <h3 class="ed__act">The British Collective</h3>
          <p class="ed__bio"{en(f"Omar, Junior Giscombe and Don{NB}E are British soul singers, each with a career of his own. As The British Collective they shared the stage in Bardowick.")}>Omar, Junior Giscombe und Don{NB}E sind britische Soulsänger, jeder mit eigener Karriere. Als The British Collective standen sie in Bardowick gemeinsam auf der Bühne.</p>
          <ul class="ed__people">
            <li><b>Omar</b><span{en("Singer and multi-instrumentalist from London. On YouTube:")}>Sänger und Multiinstrumentalist aus London. Bei YouTube:</span><i>{yt("Omar There's Nothing Like This", "There’s Nothing Like This")} (1990)</i></li>
            <li><b>Junior</b><span{en("Junior Giscombe from London. This single took him to number 2 in the US R&amp;B charts:")}>Junior Giscombe aus London. Mit dieser Single kam er in den USA auf Platz 2 der R&amp;B-Charts:</span><i>{yt("Junior Mama Used to Say", "Mama Used to Say")} (1981)</i></li>
            <li><b>Don{NB}E</b><span{en("Singer, multi-instrumentalist and producer from Brixton. On YouTube:")}>Sänger, Multiinstrumentalist und Produzent aus Brixton. Bei YouTube:</span><i>{yt("Don-E Love Makes the World Go Round", "Love Makes the World Go Round")} (1992)</i></li>
          </ul>
          <p class="ed__sub"{en("On the decks")}>Am DJ-Pult</p>
          <ul class="ed__people ed__people--djs">
            <li><b>Akim B</b><span{en("Absolut Soul, Germany")}>Absolut Soul, Deutschland</span></li>
            <li><b>Jon Jules</b><span{en("Mi-Soul Radio, United Kingdom")}>Mi-Soul Radio, Großbritannien</span><i><a class="listen" href="https://www.mixcloud.com/jonjules7/" target="_blank" rel="noopener"{en("His mixes on Mixcloud")}>Seine Mixe auf Mixcloud</a> · <a class="listen" href="https://mi-soul.com/jon-jules/" target="_blank" rel="noopener"{en("Jon Jules at Mi-Soul")}>Jon Jules bei Mi-Soul</a></i></li>
            <li><b>Captain Funk</b><span{en("DJ from northern France")}>DJ aus Nordfrankreich</span></li>
          </ul>
          <div class="ed__links"><a class="link-arrow" href="{FILM_SRC}" data-film><span{en("Watch the film")}>Den Film ansehen</span>{ico("arrow")}</a><a class="link-arrow" href="{FB_ALBUM}" target="_blank" rel="noopener"><span{en("Photos in the Facebook group")}>Fotos in der Facebook-Gruppe</span>{ico("ext", 16)}</a></div>
        </div>
      </article>
      <article class="ed ed--next reveal" data-show="onsale soldout">
        <div class="sleeve sleeve--white" data-next-sleeve><div class="sleeve__art"><div class="sleeve__disc" style="--lab:#FDD174"></div>
          <div class="sleeve__cover"><img data-bind-cover hidden alt="" decoding="async"><span class="sleeve__hole"></span>
            <p class="sleeve__cat"><span data-bind="cat">SMH-003</span><span data-show="tba"{en("no date yet")}>offen</span><span data-show="onsale soldout" data-bind="date-short"></span></p>
            <p class="sleeve__title" data-show="tba"><small>Vol. III</small><span{en("No date yet")}>Noch kein Termin</span></p>
            <p class="sleeve__title" data-show="onsale soldout"><small><span data-bind="edition"></span><span data-bind="motto-dot"></span></small><span data-bind="live"></span></p>
          </div></div></div>
        <div class="ed__body" data-show="onsale soldout">
          <p class="ed__cat"><span data-bind="date-long"></span> · <span data-bind="venue"></span></p>
          <h3 class="ed__act" data-bind="live"></h3>
          <p class="ed__bio" data-bind="about"></p>
          <p class="ed__listen" data-bind-listen></p>
          <dl class="ed__dl"><div data-row><dt{en("On the decks")}>Am DJ-Pult</dt><dd data-bind="djs"></dd></div><div data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div><div data-row><dt>Tickets</dt><dd data-bind="price"></dd></div></dl>
          <div class="ed__links"><a class="btn btn--sm" href="#tickets" data-show="onsale">{I["ticket"]}<span{en("Buy tickets")}>Tickets kaufen</span></a></div>
        </div>
      </article>
    </div>
  </div>
</section>

<!-- ============ DIE PREMIERE IN FOTOS ============ -->
<section class="night" id="nacht" data-theme="night" aria-labelledby="h-nacht">
  <div class="night__amb" aria-hidden="true"></div>
  <div class="wrap">
    <header class="night__head">
      <p class="kicker reveal"{en("Friday 3 October 2025 · Embsen near Lüneburg")}>Freitag, 3. Oktober 2025 · Embsen bei Lüneburg</p>
      <h2 class="display h2 reveal" id="h-nacht"{en("Vol. I in photos")}>Die Premiere in Fotos</h2>
      <p class="lede reveal"{en("Thomas Laukat took photos all evening, from the neon sign at 18:16 to the DJs just before one in the morning.")}>Thomas Laukat hat den ganzen Abend fotografiert, vom Neonschild um 18:16 Uhr bis zu den DJs kurz vor eins.</p>
      <p class="night__jump reveal"><button class="link-arrow" type="button" data-lb="1816" data-lb-grid-open>{ico("grid")}<span{en(f"See all {N_PHOTOS} photos")}>Alle {N_PHOTOS} Fotos ansehen</span></button><a class="link-arrow" href="#vol2"><span{en("Go to the 2026 film")}>Weiter zum Film von 2026</span>{ico("down")}</a></p>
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
          <div><p{en(f"This is only a selection. All {N_PHOTOS} photos are in the gallery." + SAVE_HINT_EN)}>Das ist nur eine Auswahl. Alle {N_PHOTOS} Fotos stehen in der Galerie.{SAVE_HINT_DE}</p><p class="credit"><span{en("Photos:")}>Fotos:</span> Thomas Laukat · <a href="https://www.lauk.at" target="_blank" rel="noopener">lauk.at</a>. <span{en(f'Would you rather not be in a photo? <a href="mailto:{MAIL}">Write to us</a>.')}>Ihr möchtet auf einem Foto nicht zu sehen sein? <a href="mailto:{MAIL}">Schreibt uns</a>.</span></p></div>
          <button class="btn btn--ghost" type="button" data-lb="1816" data-lb-grid-open>{I["grid"]}<span{en(f"See all {N_PHOTOS} photos")}>Alle {N_PHOTOS} Fotos ansehen</span></button>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ============ VOL. II: DER ZWEITE ABEND ============ -->
<section class="vol2" id="vol2" data-theme="night" aria-labelledby="h-vol2">
  <div class="wrap vol2__grid">
    <div class="vol2__text">
      <p class="kicker reveal"{en("Vol. II · Saturday 17 October 2026 · Event-Fabrik Bardowick")}>Vol. II · Samstag, 17. Oktober 2026 · Event-Fabrik Bardowick</p>
      <h2 class="display h2 reveal" id="h-vol2"{en("<em>Back to Disco:</em><br>the second one")}><em>Back to Disco:</em><br>der zweite Abend</h2>
      <p class="vol2__btns vol2__btns--top reveal"><a class="btn" href="{FILM_SRC}" data-film>{I["play"]}<span{en("Watch the film · 1:53, with sound")}>Film ansehen · 1:53, mit Ton</span></a></p>
      {v2post}
      {own_words("vol2", "own--night")}
      <p class="vol2__p reveal"{en("Three voices from the film:")}>Drei Stimmen aus dem Film:</p>
      <div class="v2said reveal">
        <blockquote class="v2said__q"><p{en("“This is a wonderful event. The moment you walk in, there’s a lovely atmosphere.”")}>„Das ist ein wunderbares Event hier. Wenn du reinkommst: eine schöne Atmosphäre.“</p>{said_play("36.4", "0:36")}</blockquote>
        <blockquote class="v2said__q"><p{en("“People of different ages and different nationalities come together right here and celebrate life.”")}>„Menschen unterschiedlichen Alters, unterschiedlicher Nationalitäten kommen genau hier zusammen, feiern das Leben.“</p>{said_play("42.6", "0:43")}</blockquote>
        <blockquote class="v2said__q"><p lang="en">“Soul is about togetherness, it’s about love, and The British Collective really enjoyed it tonight. So I’ll say: Soul meets Heide is the place to be. Make sure you come down.”</p><p class="v2said__tr" lang="de"{en("")}>Übersetzt: „Bei Soul geht es um Zusammengehörigkeit und Liebe, und The British Collective hatte einen tollen Abend. Also sage ich: Soul meets Heide, da muss man hin. Kommt unbedingt vorbei!“</p><footer{en(BC_FILM_EN)}>{BC_FILM_DE}</footer>{said_play("54", "0:54")}</blockquote>
      </div>
      <p class="vol2__p reveal"{en("Kerstin has put the photos of the night in the Facebook group.")}>Die Fotos des Abends hat Kerstin in die Facebook-Gruppe gestellt.</p>
      <p class="vol2__btns reveal"><a class="btn btn--ghost" href="{FB_ALBUM}" target="_blank" rel="noopener">{I["fb"]}<span{en("Photos in the Facebook group")}>Fotos in der Facebook-Gruppe</span></a><button class="btn btn--ghost" type="button" data-share="film">{I["share"]}<span{en("Send the film to friends")}>Film an Freunde schicken</span></button></p>
    </div>
    <a class="v2disc reveal" href="{FILM_SRC}" data-film aria-label="Film von Vol. II abspielen, 1 Minute 53, mit Ton" data-en-aria-label="Play the film of Vol. II, 1 minute 53, with sound">{disc_svg()}</a>
  </div>
</section>

<!-- ============ MORGEN ============ -->
<div class="dawn" data-theme="night" aria-hidden="true">
  <span class="theme-mark" data-theme="paper" style="height:36%"></span>
  <div class="dawn__sun"></div>
  <div class="dawn__hill"><svg viewBox="0 0 1600 220"><path fill="#F8EDE0" d="M-40,120C220,60 420,96 660,124C900,152 1160,70 1640,104V230H-40Z"/></svg></div>
</div>

<!-- ============ STIMMEN ============ -->
<section class="sec voices" id="stimmen" data-theme="paper" aria-labelledby="h-stimmen">
  <div class="wrap">
    <header class="sec__head">
      <h2 class="display h2 reveal" id="h-stimmen"{en("What guests said about the first night")}>Stimmen zur Premiere</h2>
      <p class="lede reveal"{en("This is what guests wrote after Vol. I in 2025.")}>Das haben Gäste nach der Premiere 2025 geschrieben.</p>
    </header>
    <div class="quotes">{quotes()}</div>
    <p class="origins reveal"{en("Guests came to Vol. I from all over Germany, from Flensburg to Garmisch and from Aachen to Dresden, and also from London, Manchester and even South Africa. <b>Thank you for coming all that way!</b>")}>Zur Premiere kamen Gäste aus ganz Deutschland, von Flensburg bis Garmisch und von Aachen bis Dresden, dazu aus London, Manchester und sogar aus Südafrika. <b>Danke, dass ihr so weit gereist seid!</b></p>
  </div>
</section>

<!-- ============ KERSTIN & TEAM ============ -->
<section class="sec host" id="team" data-theme="paper" aria-labelledby="h-host">
  <div class="wrap">
    <div class="host__grid">
      <h2 class="display h2 host__h reveal" id="h-host"{en("Kerstin Schütte and her team")}>Kerstin Schütte und ihr Team</h2>
      {host_fig}
      <div class="host__text">
        <p class="reveal"{en("Soul meets Heide was Kerstin’s idea. She’s from Lüneburg, loves live music and wanted to put on the kind of night she’d been missing herself.")}>Kerstin hat sich Soul meets Heide ausgedacht. Sie kommt aus Lüneburg, liebt Live-Musik und wollte einen Abend auf die Beine stellen, wie sie ihn selbst vermisst hat.</p>
        {own_words("host", "own--paper")}
        <p class="reveal"><span{en("If you have questions, just call Kerstin or email her:")}>Wenn ihr Fragen habt, ruft Kerstin einfach an oder schreibt ihr:</span> {help_line}</p>
      </div>
      <div class="host__said">
        <p class="reveal"{en("In the film of Vol. II Kerstin says:")}>Im Film vom zweiten Abend sagt Kerstin:</p>
        <blockquote class="host__quote reveal"{en("“It’s my passion project. Soul meets Heide came from deep in my heart, and I’m so happy about all the feedback, so many kind words from people who were so moved.”")}>„Es ist mein Herzensprojekt. Soul meets Heide ist entstanden aus ganz tiefem Herzen, und ich freue mich so über das ganze Feedback, so viele liebe Worte von Menschen, die so berührt sind.“</blockquote>
        <p class="host__btns reveal"><a class="btn btn--line" href="{FILM_SRC}#t={KERSTIN_AT}" data-film data-film-at="{KERSTIN_AT}">{I["play"]}<span{en("See Kerstin in the film · from 1:16")}>Kerstin im Film sehen · ab 1:16</span></a></p>
      </div>
    </div>
    <div class="team reveal">
      <div class="team__lead"><h3 class="h3"{en("The team")}>Das Team</h3>
        <p class="team__thanks"{en("Thank you to the DJs and to everyone who helped at Vol. I and Vol. II: behind the bar, doing the food, on the tech and behind the camera!")}>Danke an die DJs und an alle, die an den beiden Abenden mitgeholfen haben: an der Bar, an der Pfanne, an der Technik und hinter der Kamera!</p></div>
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
      <h2 class="display h2 reveal" id="h-info"{en("Travel, hotel and bus")}>Anreise, Hotel und Bus</h2>
      <p class="lede reveal" data-show="tba"{en("This is how it worked at Vol. II in 2026. The venue and hotel for Vol. III aren’t set yet, so please don’t book anything yet.")}>So war es 2026 bei Vol. II. Für Vol. III stehen Ort und Hotel noch nicht fest, bucht also bitte noch nichts.</p>
      <p class="lede reveal" data-show="onsale soldout"{en("This is how it worked at Vol. II in 2026.")}>So war es 2026 bei Vol. II.</p>
      <p class="info__tools reveal"><button class="btn btn--line btn--sm" type="button" data-share="infos">{I["share"]}<span{en("Send these details to friends")}>Diese Infos an Freunde schicken</span></button><button class="btn btn--line btn--sm" type="button" data-print>{I["print"]}<span{en("Print the essentials")}>Das Wichtigste drucken</span></button></p>
    </header>

    <div class="info__grid">
      {card("2026", "Ort", "Venue", "Event-Fabrik Bardowick", "Event-Fabrik Bardowick", "Viti-Furth 2, 21357 Bardowick. Die Event-Fabrik ist eine Diskothek mit zwei Tanzflächen, mehreren Bars, einer Lounge und einem eigenen Raucherbereich.", "Viti-Furth 2, 21357 Bardowick. The Event-Fabrik is a club with two dance floors, several bars, a lounge and a separate smoking area.", venue_links)}
      {card("2026", "Hotel", "Hotel", "Heide Hotel Reinstorf", "Heide Hotel Reinstorf", "Alte Schulstraße 6, 21400 Reinstorf, rund 20 km von der Event-Fabrik entfernt. Reserviert haben die Gäste mit dem Stichwort <b>„Soul meets Heide“</b>. Zimmerpreise nennt das Hotel.", "Alte Schulstraße 6, 21400 Reinstorf, about 20 km (12 miles) from the Event-Fabrik. Guests quoted <b>“Soul meets Heide”</b> when booking. Ask the hotel for room prices.", hotel_links, cls="card--wide")}
      {card("2026", "Bus", "Bus", "Mit dem Bus hin und zurück", "There and back by bus", "Um <b>20 Uhr</b> fuhr der Bus am Heide Hotel ab, um <b>2 Uhr</b> ging es von der Event-Fabrik zurück. Hin und zurück kostete das <b>10 €</b> pro Person. Die Bustickets gab es am selben Abend zwischen 19 und 20 Uhr in der Hotellobby.", "The bus left the Heide Hotel at <b>8 pm</b> and set off back from the Event-Fabrik at <b>2 am</b>. A return ticket cost <b>€10</b> per person. Bus tickets were sold in the hotel lobby between 7 and 8 pm that evening.")}
      {card("Vol. III", "Barriere&shy;freiheit", "Accessi&shy;bility", "Sagt uns, was ihr braucht", "Tell us what you need", "Ob es Stufen gibt und wo man sitzen kann, hängt vom Ort ab. Bei Vol. II gab es Bühnenlicht mit schnellen Lichtwechseln. Wenn ihr etwas Bestimmtes braucht, ruft Kerstin an oder schreibt ihr, gern schon jetzt.", "Whether there are steps and where you can sit depends on the venue. Vol. II had flashing stage lights. If you need something in particular, call or email Kerstin; you’re welcome to do that now.", contact_links, cls="card--acc")}
      {card("2026", "Anreise", "Getting there", "Auto, Bahn, Flugzeug", "Car, train, plane", travel_rows, "", cls="card--full")}
    </div>
    <div class="route reveal">
      <div><h3{en("Sketch map")}>Lageskizze</h3>
        <ul class="route__list"><li{en("Hamburg to Bardowick: about 45 km (28 miles)")}>Hamburg bis Bardowick: rund 45 km</li><li{en("Lüneburg to Bardowick: 6 km (4 miles)")}>Lüneburg bis Bardowick: 6 km</li><li{en("Heide Hotel in Reinstorf to the Event-Fabrik: about 20 km (12 miles), by bus in 2026")}>Heide Hotel in Reinstorf bis zur Event-Fabrik: rund 20 km, 2026 mit dem Bus</li></ul>
        <p class="route__notep"><small class="route__note"{en("Sketch, not to scale.")}>Skizze, nicht maßstäblich.</small></p></div>
      {route_svg()}
    </div>
  </div>
</section>

<!-- ============ NEUES ============ -->
<section class="sec" id="news" data-theme="paper" aria-labelledby="h-news">
  <div class="wrap">
    <div class="news__top">
      <header class="sec__head">
        <h2 class="display h2 reveal" id="h-news"{en("News from Kerstin")}>Neues von Kerstin</h2>
        <p class="lede reveal"{en("Our Facebook group has " + str(NEWS["members"]) + " members. Kerstin’s latest posts from there are shown here too, so you can read them without a Facebook account. They are translated from German.")}>Unsere Facebook-Gruppe hat {NEWS["members"]} Mitglieder. Kerstins letzte Beiträge von dort stehen auch hier, damit ihr sie ohne Facebook-Konto lesen könnt.</p>
      </header>
      <div class="news__cta reveal"><a class="btn btn--ink" href="{FB}" target="_blank" rel="noopener">{I["fb"]}<span{en("Facebook group")}>Facebook-Gruppe</span></a><a class="btn btn--ink" href="{IG}" target="_blank" rel="noopener">{I["ig"]}<span>Instagram</span></a></div>
    </div>
    <div class="feed">
{posts()}
    </div>
    <p class="news__note"{en("The posts are taken from the public Facebook group (last updated " + dstr(NEWS["stand"])[1] + "). Reading them here sends no data to Facebook. When Vol. III is and when tickets go on sale will always be on this page as well.")}>Die Beiträge stammen aus der öffentlichen Facebook-Gruppe (Stand: {dstr(NEWS["stand"])[0]}). Wenn ihr sie hier lest, gehen keine Daten an Facebook. Wann Vol. III ist und ab wann es Tickets gibt, steht immer auch auf dieser Seite.</p>
  </div>
</section>

<!-- ============ TICKETS ============ -->
<section class="tix" id="tickets" aria-labelledby="h-tix">
  <div class="tix__sky" data-theme="paper"><div class="wrap">
    <div class="tix__grid">
      <div class="tix__text">
        <p class="eyebrow reveal">Tickets · <span data-bind="edition">Vol. III</span></p>
        <h2 class="display h2 reveal" id="h-tix" data-show="tba"{en("There are no tickets yet")}>Noch gibt es keine Tickets</h2>
        <h2 class="display h2 reveal" data-show="onsale"{en("Tickets are on sale")}>Der Vorverkauf läuft</h2>
        <h2 class="display h2 reveal" data-show="soldout"{en("Sold out")}>Ausverkauft</h2>
        <p class="lede reveal" data-show="tba"{en("We’ll post here, in the Facebook group and on Instagram when Vol. III is and when tickets go on sale. You’ll be able to buy them on this page. Vol. I sold out, and so far there have never been tickets on the door, so your best bet is to ask us to let you know.")}>Wann Vol. III ist und ab wann es Tickets gibt, schreiben wir hierher, in die Facebook-Gruppe und auf Instagram. Die Tickets kauft ihr dann direkt auf dieser Seite. Die Premiere war ausverkauft, und eine Abendkasse gab es bisher nie. Lasst euch deshalb am besten Bescheid geben.</p>
        <p class="tix__last reveal" data-show="tba"{en(TIX_LAST_EN)}>{TIX_LAST_DE}</p>
        <p class="lede reveal" data-show="onsale soldout"><b data-bind="date-long"></b> · <span data-bind="venue"></span>. <span data-show="onsale"{en("Sales run through Eventim Light. You’ll find the shop further down this page.")}>Der Vorverkauf läuft über Eventim Light. Den Shop findet ihr weiter unten auf dieser Seite.</span></p>
        <dl class="tix__facts reveal" data-show="onsale soldout"><div data-row><dt>Live</dt><dd data-bind="live-full"></dd></div><div data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div><div data-row><dt{en("Price")}>Preis</dt><dd data-bind="price-full"></dd></div></dl>
        <div class="tix__actions reveal" data-show="tba soldout">
          <button class="btn btn--ink" type="button" data-alarm>{I["bell"]}<span{en(NOTIFY_EN)}>{NOTIFY_DE}</span></button>
          <button class="btn btn--line" type="button" data-share="infos">{I["share"]}<span{en("Send the details to friends")}>Infos an Freunde schicken</span></button>
        </div>
        <div class="tix__actions reveal" data-show="onsale">
          <a class="btn btn--ink" href="#shop" data-shop-load>{I["ticket"]}<span{en("Buy tickets")}>Tickets kaufen</span></a>
          <button class="btn btn--line" type="button" data-ics>{I["cal"]}<span{en("Add to calendar")}>In den Kalender</span></button>
          <button class="btn btn--line" type="button" data-share="infos">{I["share"]}<span{en("Send the details to friends")}>Infos an Freunde schicken</span></button>
        </div>
        <p class="tix__fine reveal" data-show="onsale"{en("Tickets are only sold in advance. So far there have never been tickets on the door.")}>Tickets gibt es nur im Vorverkauf. Eine Abendkasse gab es bisher nie.</p>
      </div>
      <div class="ticket reveal" aria-hidden="true" data-show="onsale soldout">
        <div class="ticket__top">{img("0057", "430px", "", "", extra=' class="bg"')}
          <p class="ticket__row"><span{en("Admit one")}>Eintritt: 1 Person</span><span class="nowrap"><span{en("No.")}>Nr.</span>&nbsp;<span data-bind="num">003</span></span></p>
          <p class="ticket__vol" data-show="tba">Vol. <em>III</em></p>
          <p class="ticket__vol" data-show="onsale soldout" data-bind="edition"></p>
          {word_use("ticket__logo")}
        </div>
        <div class="ticket__stub">
          <dl class="ticket__facts">
            <div><dt{en("Date")}>Datum</dt><dd data-bind="date-short"></dd></div>
            <div data-show="onsale soldout"><dt{en("Venue")}>Ort</dt><dd data-bind="venue"></dd></div>
            <div data-row><dt{en("Doors")}>Einlass</dt><dd data-bind="doors"></dd></div>
            <div><dt{en("Music")}>Musik</dt><dd>Soul · Funk · Disco</dd></div>
            <div><dt>Tickets</dt><dd data-show="tba"{en("So far in advance only")}>Bisher nur Vorverkauf</dd><dd data-show="onsale soldout"{en("In advance only")}>Nur Vorverkauf</dd></div>
          </dl>
          <div class="ticket__bar"></div>
        </div>
      </div>
    <details class="how reveal" id="kartenkauf" data-how open>
      <summary><h3 class="h3"{en("How to buy tickets")}>So läuft der Kartenkauf</h3></summary>
      <ol class="how__steps">
        <li><span data-show="tba soldout"{en("When tickets go on sale, the Eventim Light shop appears on this website, in your browser’s language. You choose how many tickets you need and see the price and the ways to pay before you confirm anything. If a payment from abroad fails, write to Kerstin.")}>Wenn der Vorverkauf beginnt, erscheint der Shop von Eventim Light auf dieser Website. Ihr wählt aus, wie viele Tickets ihr braucht, und seht Preis und Zahlarten, bevor ihr etwas bestätigt.</span><span data-show="onsale"{en("The Eventim Light shop opens here on this page, in your browser’s language. You choose how many tickets you need and see the price and the ways to pay before you confirm anything. If a payment from abroad fails, write to Kerstin.")}>Der Shop von Eventim Light öffnet sich hier auf der Seite. Ihr wählt aus, wie viele Tickets ihr braucht, und seht Preis und Zahlarten, bevor ihr etwas bestätigt.</span></li>
        <li><span{en("The tickets arrive by email as PDFs. If you order for several people, all the tickets go to your email address. You can print them, show them on your phone or add them to Apple Wallet or Google Wallet.")}>Die Tickets kommen als PDF per E-Mail. Wer mehrere Tickets bestellt, bekommt sie alle an eine E-Mail-Adresse. Ihr könnt sie ausdrucken, auf dem Handy zeigen oder in Apple Wallet oder Google Wallet ablegen.</span></li>
      </ol>
      <p class="how__help"><span{en("If you get stuck while ordering, if one of you can’t come after all or if you want to pass a ticket on, get in touch with Kerstin:")}>Wenn ihr beim Bestellen nicht weiterkommt, wenn jemand von euch doch nicht mitkommen kann oder wenn ihr ein Ticket weitergeben möchtet, meldet euch bei Kerstin:</span> {help_line}<span class="how__sup" data-show="onsale soldout"{en(" Eventim Light’s support also answers questions about a completed order, via the contact form in the shop.")}> Fragen zu einer abgeschlossenen Bestellung beantwortet auch der Support von Eventim Light über das Kontaktformular im Shop.</span></p>
    </details>
    </div>
  </div></div>
  <div class="tix__dusk" data-theme="night"><div class="wrap">
    <div class="shop reveal" id="shop" data-show="onsale">
      <div class="shop__gate">
        <div>
          <h3{en("Ticket shop")}>Ticketshop</h3>
          <p{en("The shop belongs to Eventim Light and opens here on this page. Your browser only connects to Eventim once you open it, as with any online shop. It follows your browser’s language, so it should appear in English.")}>Der Shop gehört zu Eventim Light und öffnet sich hier auf der Seite. Erst wenn ihr ihn öffnet, verbindet sich euer Browser mit Eventim, so wie bei jedem Online-Shop.</p>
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
if(l!=='en')l='de';
var els=[].slice.call(d.querySelectorAll('[data-en]'));els.forEach(function(e){e.dataset.de=e.innerHTML});
var at=[];['aria-label'].forEach(function(a){[].forEach.call(d.querySelectorAll('[data-en-'+a+']'),function(e){at.push([e,a,e.getAttribute(a),e.getAttribute('data-en-'+a)])})});
function set(){r.lang=l;els.forEach(function(e){e.innerHTML=l==='en'?e.dataset.en:e.dataset.de});at.forEach(function(x){x[0].setAttribute(x[1],l==='en'?x[3]:x[2])});
[].forEach.call(d.querySelectorAll('.lang button'),function(b){b.setAttribute('aria-pressed',String(b.dataset.lang===l))})}
d.addEventListener('click',function(e){var b=e.target.closest('.lang button');if(b){l=b.dataset.lang;try{localStorage.setItem('smh-lang',l)}catch(x){}set()}
if(e.target.closest('.head__menu'))d.getElementById('menu').showModal();var c=e.target.closest('[data-close]');if(c)c.closest('dialog').close()});
set()})();
</script>'''


def legal_page(title_de, title_en, body, base=""):
    return (head_html(f"{title_de} · Soul meets Heide", f"{title_en} · Soul meets Heide", title_de + " von Soul meets Heide", title_en + ", Soul meets Heide", base=base)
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
<h2 class="h3"{en("Liability")}>Haftungshinweise</h2>
<p{en("Disclaimer: The contents of these pages were created with care and to the best of our knowledge, but serve information purposes only and have no legally binding effect, unless they are legally required information (such as this legal notice, the privacy policy or mandatory consumer information). We reserve the right to change or delete the contents in whole or in part, as far as contractual obligations remain unaffected. All offers are non-binding.")}>Haftungsausschluss: Die Inhalte unserer Seiten wurden sorgfältig und nach unserem aktuellen Kenntnisstand erstellt, dienen jedoch nur der Information und entfalten keine rechtlich bindende Wirkung, sofern es sich nicht um gesetzlich verpflichtende Informationen (z. B. das Impressum, die Datenschutzerklärung oder verpflichtende Belehrungen von Verbrauchern) handelt. Wir behalten uns vor, die Inhalte vollständig oder teilweise zu ändern oder zu löschen, soweit vertragliche Verpflichtungen unberührt bleiben. Alle Angebote sind freibleibend und unverbindlich.</p>
<p{en("Links to other websites: The contents of external websites to which we refer directly or indirectly are outside our area of responsibility. The respective provider or operator is always responsible for the content of linked pages.")}>Links auf fremde Webseiten: Die Inhalte fremder Webseiten, auf die wir direkt oder indirekt verweisen, liegen außerhalb unseres Verantwortungsbereiches. Für die Inhalte der verlinkten Seiten ist stets der jeweilige Anbieter oder Betreiber der Seiten verantwortlich.</p>
<h2 class="h3"{en("Credits")}>Bildnachweise</h2>
<p><span{en("All photos on this site were taken by Thomas Laukat at Vol. I in 2025")}>Alle Fotos auf dieser Seite hat Thomas Laukat bei der Premiere 2025 aufgenommen</span> (<a href="https://www.lauk.at" target="_blank" rel="noopener">lauk.at</a>). <span{en("Typefaces: Fraunces and Archivo (SIL Open Font License).")}>Schriften: Fraunces und Archivo (SIL Open Font License).</span></p>
<h2 class="h3"{en("Consumer dispute resolution")}>Verbraucherstreitbeilegung</h2>
<p{en("We are neither obliged nor willing to take part in dispute resolution proceedings before a consumer arbitration board.")}>Wir sind zur Teilnahme an einem Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle weder verpflichtet noch bereit.</p>'''
    return legal_page("Impressum", "Legal notice", b)


def datenschutz():
    b = f'''<h1 class="display h2"{en("Privacy")}>Datenschutz</h1>
<p class="lede"{en("This site sets no cookies and does not analyse visits. Content from other providers is only loaded when you open it.")}>Diese Seite setzt keine Cookies und wertet keine Besuche aus. Inhalte anderer Anbieter werden erst geladen, wenn ihr sie öffnet.</p>
<h2 class="h3"{en("Who is responsible")}>Verantwortliche</h2>
<p>Kerstin Schütte Veranstaltungen, Ovelgönner Weg 65, 21335 Lüneburg · <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2 class="h3"{en("Visiting the site")}>Aufruf der Seite</h2>
<p{en("The site consists of static files. When you open it, the hosting provider (currently GitHub Pages, GitHub Inc., USA) processes your IP address, the time and the requested file, because the page cannot be delivered and kept secure without them. Legal basis: our legitimate interest in running the site (Art. 6(1)(f) GDPR). Data may be transferred to the USA in the process. GitHub describes the basis for this and how long it keeps access data in its " + GH_PRIV_EN + ". We ourselves keep no visitor statistics and have no access to these logs.")}>Die Seite besteht aus statischen Dateien. Wenn ihr sie aufruft, verarbeitet der Hosting-Anbieter (derzeit GitHub Pages, GitHub Inc., USA) eure IP-Adresse, den Zeitpunkt und die abgerufene Datei, weil sich die Seite sonst nicht ausliefern und absichern lässt. Rechtsgrundlage ist unser berechtigtes Interesse am Betrieb der Seite (Art. 6 Abs. 1 lit. f DSGVO). Dabei können Daten in die USA übermittelt werden. Auf welcher Grundlage das geschieht und wie lange GitHub Zugriffsdaten speichert, steht in der <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">Datenschutzerklärung von GitHub</a>. Wir selbst führen keine Besucherstatistik und haben keinen Zugriff auf diese Protokolle.</p>
<h2 class="h3"{en("Cookies and tracking")}>Cookies und Tracking</h2>
<p{en("We set no cookies and use no analytics or advertising services. Fonts, photos and the film come from this site itself. Your browser remembers two settings on your own device (the language and whether you have paused the animations). They are not sent to us.")}>Wir setzen keine Cookies und nutzen keine Analyse- oder Werbedienste. Schriften, Fotos und der Film kommen von dieser Seite selbst. Euer Browser merkt sich auf eurem eigenen Gerät zwei Einstellungen (die Sprache und ob ihr die Animationen angehalten habt). An uns werden sie nicht übertragen.</p>
<h2 class="h3"{en("News of the date and contact by email")}>Nachricht zum Termin und Kontakt per E-Mail</h2>
<p{en("If you write to us or ask to be notified about the date, we use your email address and your message only to answer you and to tell you the date of Vol. III and when tickets go on sale. After that we delete your address, or earlier if you ask us to. If you would like to hear from us in future years too, please say so in your message. Legal basis: your request (Art. 6(1)(b) GDPR) and, for the notification, your consent (Art. 6(1)(a) GDPR), which you can withdraw at any time by email.")}>Wenn ihr uns schreibt oder euch Bescheid geben lasst, verwenden wir eure E-Mail-Adresse und eure Nachricht nur, um euch zu antworten und euch Termin und Vorverkaufsstart von Vol. III mitzuteilen. Danach löschen wir die Adresse, auf Wunsch auch früher. Wer auch in den nächsten Jahren Bescheid bekommen möchte, schreibt das bitte in die Nachricht. Rechtsgrundlage ist eure Anfrage (Art. 6 Abs. 1 lit. b DSGVO) und bei der Nachricht zum Termin eure Einwilligung (Art. 6 Abs. 1 lit. a DSGVO). Die Einwilligung könnt ihr jederzeit per E-Mail widerrufen.</p>
<h2 class="h3"{en("Calendar subscription and RSS")}>Kalender-Abo und RSS</h2>
<p{en("If you subscribe to the calendar or the RSS feed, your calendar or reader app regularly fetches a file from this site. That counts as an ordinary visit to the site. We do not learn who subscribes.")}>Wenn ihr den Kalender oder den RSS-Feed abonniert, ruft eure Kalender- oder Lese-App regelmäßig eine Datei von dieser Seite ab. Das zählt wie ein gewöhnlicher Seitenaufruf. Wer abonniert, erfahren wir nicht.</p>
<h2 class="h3"{en("Ticket shop (Eventim Light)")}>Ticketshop (Eventim Light)</h2>
<p{en("Ticket sales run through Eventim Light. On every visit the shop is only embedded after you press the button to open it. From then on your browser exchanges data directly with Eventim (CTS EVENTIM). Eventim may set its own cookies and asks for your consent itself. Eventim’s privacy policy, which you will find in the shop, applies to the purchase.")}>Der Ticketverkauf läuft über Eventim Light. Der Shop wird bei jedem Besuch erst eingebunden, wenn ihr den Knopf zum Öffnen drückt. Ab dann tauscht euer Browser Daten direkt mit Eventim (CTS EVENTIM) aus. Eventim kann eigene Cookies setzen und fragt dafür selbst nach eurer Einwilligung. Für den Kauf gelten die Datenschutzhinweise von Eventim, die ihr im Shop findet.</p>
<h2 class="h3"{en("Links to other sites")}>Links zu anderen Seiten</h2>
<p{en("The news section shows the host’s posts as plain text. Nothing from other providers is loaded while you read. Data only goes to Facebook, Instagram, YouTube, Mixcloud, Mi-Soul, Google (Maps, Calendar, Gmail), Outlook, Deutsche Bahn, the Lüneburg tourist office or the hotel when you follow one of the links. Their privacy policies then apply.")}>Unter „Neues“ stehen die Beiträge der Gastgeberin als reiner Text. Beim Lesen wird nichts von anderen Anbietern geladen. Daten gehen erst dann an Facebook, Instagram, YouTube, Mixcloud, Mi-Soul, Google (Maps, Kalender, Gmail), Outlook, die Deutsche Bahn, die Lüneburg-Touristik oder das Hotel, wenn ihr einem der Links folgt. Dort gelten deren Datenschutzhinweise.</p>
<h2 class="h3"{en("Photos and film")}>Fotos und Film</h2>
<p{en("The photos and the film show guests of our events. We publish them because we have a legitimate interest in showing what these nights are like (Art. 6(1)(f) GDPR). You can object at any time: if you appear in a picture and would rather not, write to us and we will take it off the site.")}>Die Fotos und der Film zeigen Gäste unserer Veranstaltungen. Wir veröffentlichen sie, weil wir ein berechtigtes Interesse daran haben, zu zeigen, wie diese Abende sind (Art. 6 Abs. 1 lit. f DSGVO). Ihr könnt dem jederzeit widersprechen. Wenn ihr auf einem Bild zu sehen seid und das nicht möchtet, schreibt uns, und wir nehmen es von der Seite.</p>
<h2 class="h3"{en("Your rights")}>Eure Rechte</h2>
<p{en("You have the right of access, and the rights to correction, deletion, restriction of processing, data portability and objection. An email to the address above is enough. You can also complain to a data protection authority, for example the State Commissioner for Data Protection of Lower Saxony.")}>Ihr habt das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Eine E-Mail an die Adresse oben genügt. Außerdem könnt ihr euch bei einer Datenschutzaufsichtsbehörde beschweren, zum Beispiel beim Landesbeauftragten für den Datenschutz Niedersachsen.</p>
<p class="legal__stand"{en("Last updated December 2026")}>Stand: Dezember 2026</p>'''
    return legal_page("Datenschutz", "Privacy", b)


def notfound():
    """404-Seite. Sie wird unter beliebigen Adressen ausgeliefert, deshalb mit fester Basisadresse (site.url)."""
    b = f'''<h1 class="display h2"{en("This page does not exist")}>Diese Seite gibt es nicht</h1>
<p class="lede"{en("The link may be out of date. Everything about Soul meets Heide is on the homepage.")}>Vielleicht ist der Link veraltet. Alles über Soul meets Heide steht auf der Startseite.</p>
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
         "X-WR-CALNAME:Soul meets Heide", "X-WR-CALDESC:Termine von Soul meets Heide\\, Lüneburgs Soul Night", "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
    L += ev("smh-001", "2025-10-03", "Soul meets Heide Vol. I, live: D-Train", "Embsen bei Lüneburg")
    L += ev("smh-002", "2026-10-17", "Soul meets Heide Vol. II, live: The British Collective", "Event-Fabrik Bardowick, Viti-Furth 2, 21357 Bardowick")
    if EV.get("presaleStart"):
        L += ev("smh-003-vvk", EV["presaleStart"], f"Soul meets Heide {EV.get('edition', '')}: Vorverkauf beginnt", "", "Tickets gibt es nur im Vorverkauf: " + SITE.get("url", ""))
    if EV.get("date"):
        live = " · ".join(EV.get("lineup", {}).get("live", []))
        L += ev("smh-003", EV["date"], f"Soul meets Heide {EV.get('edition', '')}" + (f", live: {live}" if live else ""),
                ", ".join(x for x in (EV.get("venue"), EV.get("city")) if x), "Tickets gibt es nur im Vorverkauf: " + SITE.get("url", ""))
    L.append("END:VCALENDAR")
    return "\r\n".join(L) + "\r\n"


def rss():
    """Feed mit Kerstins Beiträgen. Die Einträge führen auf diese Seite; der Link zum Facebook-Original steht im Text."""
    url = SITE.get("url", "")
    items = []
    if EV.get("date"):
        dde = dstr(EV["date"])[0]
        where = ", ".join(x for x in (EV.get("venue"), EV.get("city")) if x)
        items.append(f"<item><title>{esc('Der Termin steht fest: Soul meets Heide ' + EV.get('edition', '') + ' am ' + dde)}</title><link>{url}#tickets</link><guid isPermaLink=\"false\">smh-termin-{EV['date']}</guid>"
                     f"<description>{esc(dde + (' · ' + where if where else '') + '. Tickets gibt es nur im Vorverkauf: ' + url + '#tickets')}</description></item>")
    if EV.get("presaleStart"):
        items.append(f"<item><title>{esc('Der Vorverkauf für Soul meets Heide ' + EV.get('edition', '') + ' beginnt am ' + dstr(EV['presaleStart'])[0])}</title><link>{url}#tickets</link><guid isPermaLink=\"false\">smh-vvk-{EV['presaleStart']}</guid>"
                     f"<description>{esc('Tickets gibt es nur im Vorverkauf: ' + url + '#tickets')}</description></item>")
    for p in NEWS["posts"]:
        y, m, d = map(int, p["date"].split("-"))
        pub = datetime.datetime(y, m, d, 10, 0).strftime("%a, %d %b %Y %H:%M:%S +0100")
        title = p["de"].split("\n")[0][:90]
        items.append(f"<item><title>{esc(title)}</title><link>{url}#news</link><guid isPermaLink=\"false\">{esc(p['url'])}</guid><pubDate>{pub}</pubDate>"
                     f"<description>{esc(p['de'] + chr(10) + chr(10) + 'Original in der Facebook-Gruppe: ' + p['url'])}</description></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Soul meets Heide: Neues</title>'
            f'<link>{url}</link><description>Kerstins Beiträge aus der Facebook-Gruppe von Soul meets Heide. Termin und Vorverkaufsstart erscheinen hier als eigene Einträge.</description><language>de</language>'
            + "".join(items) + "</channel></rss>\n")


MONTHS = "|".join(MON_DE + MON_EN)


def typo(h):
    """Geschützte Leerzeichen: „45 km“, „20 Uhr“, „10 €“, „8 pm“, „Vol. III“, „3. Oktober“ bleiben zusammen."""
    nb = "\u00a0"
    h = re.sub(r"(\d) (km|Uhr|€)(?![\w-])", r"\1" + nb + r"\2", h)
    h = re.sub(r"(?<![\d:])(\d{1,2}) (am|pm)\b", r"\1" + nb + r"\2", h)
    h = re.sub(r"\bVol\. (I{1,3}|IV|V|\d)\b", "Vol." + nb + r"\1", h)
    h = re.sub(r"(\d) (miles?|Minuten|MB)\b", r"\1" + nb + r"\2", h)
    h = re.sub(r"(</a>) (\(\d{4}\))", r"\1" + nb + r"\2", h)          # Jahr hinter einem Songtitel
    h = re.sub(r"Event-Fabrik(?![+\w])", "Event\u2011Fabrik", h)          # nicht in Adressen von Kartenlinks
    h = h.replace("Mi-Soul", "Mi\u2011Soul").replace("Line-up", "Line\u2011up")
    h = h.replace(" · ", nb + "· ")
    h = re.sub(r"(?<![\w-])(A|B|RB) (\d{1,3})(?![\d:])", r"\1" + nb + r"\2", h)
    h = h.replace("E-Mail", "E\u2011Mail").replace("Live-Act", "Live\u2011Act")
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
