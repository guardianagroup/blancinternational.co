"""Descarga las fotos de las noticias desde Wikimedia Commons (licencias libres),
las recorta a 16:9 y las guarda en varios tamaños WebP para que carguen rápido.

Se ejecuta en GitHub Actions antes de build.py. Guarda en static/img/photos.json
la autoría y la licencia de cada foto para el pie de foto (obligatorio en CC BY-SA).
Si una foto falla, la noticia sigue saliendo con su portada de cifras.
"""
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "static", "img")
SRC = os.path.join(ROOT, "data", "photos.json")
UA = "BlancInternational/1.0 (https://blancinternational.co; redaccion@blancinternational.co)"
SIZES = (640, 1024, 1600)


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def clean(html):
    t = re.sub(r"<[^>]+>", "", html or "")
    return re.sub(r"\s+", " ", t).strip()


def info(filename):
    q = urllib.parse.urlencode({
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiurlwidth": "2000", "titles": "File:" + filename})
    j = json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))
    page = next(iter(j["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    m = ii.get("extmetadata", {})
    return {
        "thumb": ii.get("thumburl") or ii["url"],
        "page": ii.get("descriptionurl"),
        "author": clean(m.get("Artist", {}).get("value")) or "Autor desconocido",
        "license": clean(m.get("LicenseShortName", {}).get("value")) or "Licencia libre",
        "license_url": m.get("LicenseUrl", {}).get("value") or ii.get("descriptionurl"),
    }


def crop169(img):
    w, h = img.size
    target = 16 / 9
    if w / h > target:            # muy ancha: recorta los lados
        nw = int(h * target)
        x = (w - nw) // 2
        return img.crop((x, 0, x + nw, h))
    nh = int(w / target)           # muy alta: recorta arriba y abajo, algo más abajo
    y = int((h - nh) * 0.45)
    return img.crop((0, y, w, y + nh))


def main():
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    manifest_path = os.path.join(OUT, "photos.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    wanted = json.load(open(SRC, encoding="utf-8"))["photos"]
    ok = 0
    for slug, p in wanted.items():
        files = [os.path.join(OUT, f"{slug}-{w}.webp") for w in SIZES]
        prev = manifest.get(slug, {})
        if prev.get("commons") == p["commons"] and all(os.path.exists(f) for f in files):
            prev.update({"caption": p.get("caption", ""), "alt": p.get("alt", "")})
            ok += 1
            continue
        try:
            meta = info(p["commons"])
            img = Image.open(io.BytesIO(get(meta["thumb"]))).convert("RGB")
            img = crop169(img)
            for w, f in zip(SIZES, files):
                img.resize((w, int(w * 9 / 16)), Image.LANCZOS).save(f, "WEBP", quality=78, method=6)
            manifest[slug] = {"commons": p["commons"], "caption": p.get("caption", ""), "alt": p.get("alt", ""),
                              "author": meta["author"][:80], "license": meta["license"],
                              "license_url": meta["license_url"], "page": meta["page"]}
            ok += 1
            print("Foto OK", slug, meta["license"], file=sys.stderr)
        except Exception as e:
            print("Foto ERROR", slug, e, file=sys.stderr)
    for slug in list(manifest):
        if slug not in wanted:
            manifest.pop(slug)
    json.dump(manifest, open(manifest_path, "w"), ensure_ascii=False, indent=1)
    print(f"Fotos listas: {ok}/{len(wanted)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Aviso: fotos no disponibles:", e, file=sys.stderr)
