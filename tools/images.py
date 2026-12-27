#!/usr/bin/env python3
"""Erzeugt alle Web-Bildgrößen (WebP) aus den Fotos, die Kerstin für die Seite ausgewählt hat.

Aufruf:  python3 tools/images.py <ordner-mit-den-ausgewaehlten-fotos>
         python3 tools/images.py <ordner> --nur-portraet     (rechnet nur Kerstins Porträt neu, die Fotos der Premiere bleiben unberührt)
Schreibt nach site/assets/img/photos/ und legt src/images.json (Maße, Farben) an.

Auf der Seite erscheinen ausschließlich diese Fotos, als Ausschnitt ohne den weißen Rand und ohne das
bisherige Logo unten rechts (p<id>-<breite>.webp). Der Fotograf wird auf der Seite im Text genannt.
"""
import os, sys, json, colorsys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "assets", "img", "photos")
SRC_PHOTOS = sys.argv[1]

L = (0.0, 0.0, 1.0, 0.80)            # Querformat: obere 80 %
PF = (0.035, 0.022, 0.965, 0.865)    # Hochformat mit weißem Rand
PHOTOS = [
    # id,      Quelldatei (Anfang),              Ausschnitt
    ("1816",  "20251003_181639000_014",   PF),
    ("1832",  "20251003_183225000_025",   PF),
    ("1915",  "20251003_191501600_278",   L),
    ("1916",  "20251003_191607000_054",   PF),
    ("1920",  "20251003_192000636_059",   PF),
    ("2005",  "20251003_200509580_121",   (0.022, 0.035, 0.978, 0.80)),
    ("2022",  "20251003_202252000_139",   PF),
    ("2036",  "20251003_203633270_161",   PF),
    ("2055",  "20251003_205554000_240",   L),
    ("2059",  "20251003_205911000_252",   (0.03, 0.0, 0.69, 1.0)),
    ("2114",  "20251003_211400000_285",   L),
    ("2115",  "20251003_211520010_213",   PF),
    ("2116",  "20251003_211645000_287",   L),
    ("2117",  "20251003_211714000_288",   L),
    ("2119",  "20251003_211904000_290",   L),
    ("2119b", "20251003_211952000_291",   L),
    ("2207",  "20251003_220721000_292",   L),
    ("2207b", "20251003_220752000_294",   L),
    ("2212",  "20251003_221210000_254",   L),
    ("2217",  "20251003_221731000_255",   L),
    ("2302",  "20251003_230250000_304",   L),
    ("2309",  "20251003_230901000_307",   L),
    ("2319",  "20251003_231948000_265",   L),
    ("2331",  "20251003_233133000_267",   L),
    ("0016",  "20251004_001617000_329",   L),
    ("0019",  "20251004_001927000_333",   L),
    ("0019b", "20251004_001931000_334",   L),
    ("0057",  "20251004_005711000_346.jpg", L),
    ("0057b", "20251004_005716000_347",   L),
    ("0057c", "20251004_005729000_348",   L),
    ("0058",  "20251004_005851000_349",   (0.0, 0.0, 1.0, 0.78)),
    ("0058b", "20251004_005853000_350",   (0.0, 0.0, 1.0, 0.78)),
]
WIDTHS = [1600, 1100, 720, 420]
# Kerstins Porträt für den Abschnitt „Kerstin Schütte und ihr Team“ (von ihr selbst dazugegeben). Es gehört nicht zur Galerie der Premiere.
PORTRAITS = [
    # id,        Quelldatei (Anfang),                    Ausschnitt
    ("kerstin", "kerstin-schuette-soul-meets-heide",   (0.0, 0.0, 1.0, 1.0)),
]
PORTRAIT_WIDTHS = [960, 640, 420]
ONLY_PORTRAIT = "--nur-portraet" in sys.argv


def hexc(rgb): return "#%02x%02x%02x" % tuple(int(max(0, min(255, round(v)))) for v in rgb)


def tone(im):
    """zwei Platzhalterfarben (oben/unten), leicht gesättigt und abgedunkelt"""
    t = im.convert("RGB").resize((2, 2), Image.BOX)
    px = [t.getpixel((x, y)) for y in range(2) for x in range(2)]
    def mix(a, b): return tuple((a[i] + b[i]) / 2 for i in range(3))
    def punch(c):
        h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
        r, g, b = colorsys.hls_to_rgb(h, min(max(l * 0.82, 0.10), 0.46), min(1.0, s * 1.25 + 0.06))
        return (r * 255, g * 255, b * 255)
    return hexc(punch(mix(px[0], px[1]))), hexc(punch(mix(px[2], px[3])))


def derive(im, name, widths, quality=78):
    w, h = im.size
    sizes = []
    for tw in widths:
        if tw > w:
            continue
        r = im if tw == w else im.resize((tw, round(h * tw / w)), Image.LANCZOS)
        r.save(os.path.join(OUT, f"{name}-{r.width}.webp"), "WEBP", quality=quality, method=6)
        sizes.append(r.width)
    if w < widths[0] and w not in sizes:
        im.save(os.path.join(OUT, f"{name}-{w}.webp"), "WEBP", quality=quality, method=6)
        sizes.append(w)
    return {"w": w, "h": h, "sizes": sorted(set(sizes), reverse=True)}


os.makedirs(OUT, exist_ok=True)
MANIFEST = os.path.join(ROOT, "src", "images.json")
manifest = json.load(open(MANIFEST)) if ONLY_PORTRAIT else {"photos": {}}
files = sorted(os.listdir(SRC_PHOTOS))
for pid, stem, crop in ([] if ONLY_PORTRAIT else PHOTOS):
    match = [f for f in files if f.startswith(stem)]
    if not match:
        print("FEHLT", stem); continue
    whole = ImageOps.exif_transpose(Image.open(os.path.join(SRC_PHOTOS, match[0]))).convert("RGB")
    W, H = whole.size
    x0, y0, x1, y1 = crop
    im = whole.crop((round(W * x0), round(H * y0), round(W * x1), round(H * y1)))
    m = derive(im, "p" + pid, WIDTHS)
    m["c1"], m["c2"] = tone(im)
    m["src"] = match[0]
    manifest["photos"][pid] = m
manifest["portraits"] = {}
for pid, stem, crop in PORTRAITS:
    match = [f for f in files if f.startswith(stem)]
    if not match:
        print("Porträt fehlt:", stem); continue
    whole = ImageOps.exif_transpose(Image.open(os.path.join(SRC_PHOTOS, match[0]))).convert("RGB")
    W, H = whole.size
    x0, y0, x1, y1 = crop
    im = whole.crop((round(W * x0), round(H * y0), round(W * x1), round(H * y1)))
    m = derive(im, pid, PORTRAIT_WIDTHS, quality=82)
    m["c1"], m["c2"] = tone(im)
    m["src"] = match[0]
    manifest["portraits"][pid] = m
json.dump(manifest, open(MANIFEST, "w"), indent=1)
total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print(len(manifest["photos"]), "Fotos,", round(total / 1e6, 1), "MB")
