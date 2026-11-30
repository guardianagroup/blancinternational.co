"""Descarga las fuentes de Google Fonts y las sirve desde el propio dominio.

Se ejecuta en GitHub Actions antes de build.py. Así la web no depende de
fonts.googleapis.com: menos conexiones, carga más rápida y nada de terceros.
Si algo falla, build.py vuelve a usar Google Fonts y la web sigue funcionando.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "static", "fonts")
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
URL = CFG["fonts_url"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
KEEP = {"latin", "latin-ext"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


NEEDED = {("Inter", "normal"), ("Newsreader", "normal"), ("Newsreader", "italic"), ("Playfair Display", "normal")}


def complete(blocks):
    have = set()
    for subset, block in blocks:
        if subset != "latin":
            continue
        fam = re.search(r"font-family:\s*'([^']+)'", block)
        sty = re.search(r"font-style:\s*(\w+)", block)
        if fam and sty:
            have.add((fam.group(1), sty.group(1)))
    return NEEDED <= have


def main():
    # Si ya hay un juego completo guardado (caché de GitHub), no se descarga nada
    if os.path.exists(os.path.join(OUT, "fonts.json")):
        info = json.load(open(os.path.join(OUT, "fonts.json")))
        if info.get("ok") and info.get("url") == URL and all(os.path.exists(os.path.join(ROOT, f.lstrip("/"))) for f in info.get("all", [])):
            print("Fuentes locales: reutilizadas de la caché.")
            return
    blocks = []
    for intento in range(4):
        css = get(URL).decode("utf-8")
        blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]*\})", css)
        if complete(blocks):
            break
        time.sleep(5)
    if not complete(blocks):
        # Incompleto: se borra lo local para que build.py use Google Fonts (mejor que letras rotas)
        for f in ("fonts.css", "fonts.json"):
            if os.path.exists(os.path.join(OUT, f)):
                os.remove(os.path.join(OUT, f))
        raise SystemExit("Google Fonts devolvió un juego incompleto; se usará el enlace de Google")
    os.makedirs(OUT, exist_ok=True)
    saved, out_css, preload = {}, [], []
    for subset, block in blocks:
        if subset not in KEEP:
            continue
        m = re.search(r"url\((https://[^)]+\.woff2)\)", block)
        if not m:
            continue
        src = m.group(1)
        if src not in saved:
            name = hashlib.sha1(src.encode()).hexdigest()[:12] + ".woff2"
            data = get(src)
            if len(data) < 1000:
                raise SystemExit("Fuente vacía: " + src)
            open(os.path.join(OUT, name), "wb").write(data)
            saved[src] = "/static/fonts/" + name
        local = saved[src]
        out_css.append(block.replace(src, local))
        fam = re.search(r"font-family:\s*'([^']+)'", block).group(1)
        style = re.search(r"font-style:\s*(\w+)", block).group(1)
        if subset == "latin" and style == "normal" and fam in ("Inter", "Newsreader") and local not in preload:
            preload.append(local)
    open(os.path.join(OUT, "fonts.css"), "w", encoding="utf-8").write("\n".join(out_css))
    json.dump({"ok": True, "url": URL, "preload": preload, "files": len(saved), "all": sorted(set(saved.values()))},
              open(os.path.join(OUT, "fonts.json"), "w"))
    print(f"Fuentes locales: {len(saved)} archivos, {len(out_css)} reglas, precarga {len(preload)}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # nunca romper la publicación por las fuentes
        print("Aviso: no se pudieron descargar las fuentes:", e, file=sys.stderr)
        sys.exit(0)
