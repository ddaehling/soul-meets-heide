#!/usr/bin/env python3
"""Erzeugt alle Web-Bildgrößen (WebP) aus den Originalfotos und den Film-Standbildern.

Aufruf:  python3 tools/images.py <ordner-mit-originalfotos> <ordner-mit-film-standbildern> [portrait.jpg] [ordner-album-vol2]
Schreibt nach site/assets/img/ und legt src/images.json (Maße, Farben) an.
Die Fotos tragen unten rechts das alte Logo als Wasserzeichen; die Ausschnitte lassen es bewusst weg.
"""
import os, sys, json, colorsys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "assets", "img")
SRC_PHOTOS, SRC_STILLS = sys.argv[1], sys.argv[2]
PORTRAIT = sys.argv[3] if len(sys.argv) > 3 else None
ALBUM2 = sys.argv[4] if len(sys.argv) > 4 else None
# Album „Vol. II“ (Standbilder aus dem Film), in dieser Reihenfolge
VOL2 = ["neon-music", "entrance", "bar", "spritz", "pan", "jacket", "djs", "captain-up", "decks", "dj-crowd", "clap-up", "dancing",
        "smile", "ball", "neon-call", "floor", "singer-mic", "singer-vest", "stage", "mic-crowd", "trio", "singer-blue", "phone", "clap",
        "hat", "hug", "hands", "arms", "sneakers", "absolut", "crowd-stage", "joy"]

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
STILLS = [  # id, Quelldatei, Ausschnitt
    ("ball",      "s_024.40.jpg", None),
    ("ball2",     "s_000.84.jpg", None),
    ("neon-music","s_000.20.jpg", None),
    ("neon-call", "s_028.20.jpg", None),
    ("entrance",  "s_010.80.jpg", None),
    ("decks",     "s_014.50.jpg", None),
    ("captain",   "s_022.60.jpg", None),
    ("cheer",     "s_030.60.jpg", None),
    ("clap",      "s_062.90.jpg", None),
    ("shoes",     "s_065.00.jpg", None),
    ("hat",       "s_075.60.jpg", None),
    ("stage",     "s_082.60.jpg", None),
    ("arms",      "s_104.90.jpg", None),
    ("trio",      "s_107.70.jpg", None),
    ("joy",       "s_110.80.jpg", None),
]
WIDTHS = [1600, 1100, 720, 420]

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

def derive(im, folder, name, quality=78):
    w, h = im.size
    out = {"w": w, "h": h, "sizes": []}
    for tw in WIDTHS:
        if tw > w and tw != WIDTHS[-1]:
            if not out["sizes"] and tw == min(x for x in WIDTHS if x >= w):
                pass
            continue
        r = im if tw >= w else im.resize((tw, round(h * tw / w)), Image.LANCZOS)
        fn = f"{name}-{r.width}.webp"
        r.save(os.path.join(OUT, folder, fn), "WEBP", quality=quality, method=6)
        out["sizes"].append(r.width)
    if w < WIDTHS[0] and w not in out["sizes"]:
        fn = f"{name}-{w}.webp"; im.save(os.path.join(OUT, folder, fn), "WEBP", quality=quality, method=6)
        out["sizes"].insert(0, w)
    out["sizes"] = sorted(set(out["sizes"]), reverse=True)
    out["c1"], out["c2"] = tone(im)
    return out

manifest = {"photos": {}, "film": {}}
files = sorted(os.listdir(SRC_PHOTOS))
for pid, stem, crop in PHOTOS:
    match = [f for f in files if f.startswith(stem)]
    if not match: print("FEHLT", stem); continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC_PHOTOS, match[0]))).convert("RGB")
    W, H = im.size
    x0, y0, x1, y1 = crop
    im = im.crop((round(W * x0), round(H * y0), round(W * x1), round(H * y1)))
    manifest["photos"][pid] = derive(im, "photos", "p" + pid)
    manifest["photos"][pid]["src"] = match[0]
for sid, fn, crop in STILLS:
    im = Image.open(os.path.join(SRC_STILLS, fn)).convert("RGB")
    manifest["film"][sid] = derive(im, "film", sid, quality=76)
if PORTRAIT:
    im = Image.open(PORTRAIT).convert("RGB")
    manifest["kerstin"] = derive(im, "brand", "kerstin", quality=82)
if ALBUM2:
    os.makedirs(os.path.join(OUT, "vol2"), exist_ok=True)
    manifest["vol2"] = {}
    for vid in VOL2:
        im = Image.open(os.path.join(ALBUM2, vid + ".jpg")).convert("RGB")
        manifest["vol2"][vid] = derive(im, "vol2", vid, quality=76)
    manifest["vol2_order"] = VOL2
    kf = os.path.join(ALBUM2, "kerstin-film.jpg")
    if os.path.exists(kf):
        im = Image.open(kf).convert("RGB")
        w, h = im.size
        im = im.crop((int(w * .30), 0, int(w * .30) + h, h))          # quadratischer Ausschnitt um das Gesicht
        manifest["kerstin_film"] = derive(im, "brand", "kerstin-film", quality=80)
json.dump(manifest, open(os.path.join(ROOT, "src", "images.json"), "w"), indent=1)
total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
print(len(manifest["photos"]), "Fotos,", len(manifest["film"]), "Standbilder,", round(total / 1e6, 1), "MB gesamt")
