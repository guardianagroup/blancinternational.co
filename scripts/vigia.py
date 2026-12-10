#!/usr/bin/env python3
"""Vigía de última hora.

GitHub casi nunca cumple su reloj de «cada 10 minutos» (comprobado el 10 dic. 2026: el
minuto a minuto solo se actualizaba 1 o 2 veces al día, o cuando se publicaba algo).
El vigía mira las fuentes de las agencias cada 2 minutos y, en cuanto alguna publica un
titular que el diario todavía no tiene, pide publicar el diario de nuevo.

Usa las mismas reglas que scripts/fetch_live.py (fuera redes sociales, títulos limpios,
la misma clave por titular), así que solo cuenta como nuevo lo que de verdad saldría.
"""
import json
from concurrent.futures import ThreadPoolExecutor
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_live as fl  # noqa: E402

MINUTOS = float(os.environ.get("VIGIA_MINUTOS", "55"))   # cuánto dura un turno
CADA = 120            # segundos entre dos vueltas por las fuentes
ESPACIO = 120         # mínimo entre dos publicaciones pedidas (de día): cada 2 minutos (pedido del dueño, 10 dic. 2026)
ESPACIO_NOCHE = 120   # también de noche, cada 2 minutos: noticias las 24 horas (pedido del dueño, 10 dic. 2026)
SIN_DATOS = 900       # si no se puede leer lo publicado, se pide publicar cada 15 minutos
BOGOTA = timezone(timedelta(hours=-5))


def publicado(base):
    """Lo que hoy muestra la web: las claves de sus titulares y la hora de la última actualización."""
    url = base.rstrip("/") + "/data/live.json?vigia=%d" % int(time.time())
    req = fl.urllib.request.Request(url, headers={"User-Agent": fl.UA, "Cache-Control": "no-cache"})
    with fl.urllib.request.urlopen(req, timeout=20) as r:
        j = json.loads(r.read())
    ids = {i.get("id") for i in j.get("items", []) if i.get("id")}
    return ids, fl.parse_date(j.get("updated") or "") or datetime.fromisoformat(j["updated"])


def novedades(ids, desde, feeds):
    """Titulares de las fuentes que la web aún no tiene y que salieron después de su última actualización."""
    ahora = datetime.now(timezone.utc)
    nuevos, ok = [], 0
    def una(f):
        try:
            return f, fl.parse_feed(fl.get(f["url"], 12), f)
        except Exception:
            return f, None
    with ThreadPoolExecutor(max_workers=12) as ex:
        leidas = list(ex.map(una, feeds))
    for f, got in leidas:
        if got is None:
            continue
        ok += 1
        for it in got[:15]:
            t = it.get("title", "")
            if f["id"] == "usgs":   # igual que fetch_live: «Sismo … de …»
                t = "Sismo " + t.replace(" of ", " de ")
            if fl.es_red_social(it.get("source", "")):
                continue
            t = fl.clean_title(t)
            if not t:
                continue
            k = fl.norm_key(t)
            if k in ids:
                continue
            d = fl.parse_date(it.get("date") or "") or ahora
            if desde < d <= ahora + timedelta(minutes=2):
                nuevos.append((d, it.get("source", f["id"]), t))
                ids.add(k)
    return sorted(nuevos, reverse=True), ok


def pedir_publicar(motivo):
    r = subprocess.run(["gh", "workflow", "run", "site.yml", "--ref", "main"], capture_output=True, text=True)
    fl.log(("PUBLICAR  " if r.returncode == 0 else "ERROR al pedir publicar  ") + motivo + (" · " + r.stderr.strip() if r.returncode else ""))
    return r.returncode == 0


def main():
    cfg = json.load(open(os.path.join(fl.ROOT, "config.json"), encoding="utf-8"))
    base = cfg.get("base_url") or "https://blancinternational.co"
    feeds = json.load(open(os.path.join(fl.DATA, "feeds.json"), encoding="utf-8"))["feeds"]
    fin = time.time() + MINUTOS * 60
    ultima = 0.0
    pedidas = 0
    while time.time() < fin:
        vuelta = time.time()
        noche = datetime.now(BOGOTA).hour < 5
        espacio = ESPACIO_NOCHE if noche else ESPACIO
        try:
            ids, desde = publicado(base)
        except Exception as e:
            fl.log("No se pudo leer lo publicado:", e)
            if vuelta - ultima >= SIN_DATOS and pedir_publicar("sin datos de la web"):
                ultima, pedidas = vuelta, pedidas + 1
            time.sleep(max(5, CADA - (time.time() - vuelta)))
            continue
        nuevos, ok = novedades(ids, desde, feeds)
        hora = datetime.now(BOGOTA).strftime("%H:%M")
        if nuevos:
            d, src, t = nuevos[0]
            fl.log(f"{hora} · {len(nuevos)} titulares nuevos ({ok}/{len(feeds)} fuentes). El último: {src} · {t[:90]}")
            if vuelta - ultima >= espacio and pedir_publicar(f"{len(nuevos)} titulares nuevos"):
                ultima, pedidas = vuelta, pedidas + 1
        else:
            fl.log(f"{hora} · nada nuevo ({ok}/{len(feeds)} fuentes)")
        time.sleep(max(5, CADA - (time.time() - vuelta)))
    fl.log(f"Fin del turno: {pedidas} publicaciones pedidas.")


if __name__ == "__main__":
    main()
