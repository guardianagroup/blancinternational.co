#!/usr/bin/env python3
"""Genera el diario Blanc International como sitio estático en _site/."""
import json
import os
import re
import shutil
import sys
import glob
import html
from datetime import datetime, timezone, timedelta, date
from xml.sax.saxutils import escape as xesc

import yaml
import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
BOG = timezone(timedelta(hours=-5))
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
BASE = cfg["base_url"].rstrip("/")
SECTIONS = {s["slug"]: s for s in cfg["sections"]}


def load_json(name, default):
    p = os.path.join(ROOT, "data", name)
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception as e:
            print("Aviso: no se pudo leer", name, e, file=sys.stderr)
    return default


def to_dt(v):
    if isinstance(v, datetime):
        d = v
    else:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=BOG)
    return d


def fecha_larga(d):
    d = to_dt(d).astimezone(BOG)
    return f"{DIAS[d.weekday()].capitalize()}, {d.day} de {MESES[d.month-1]} de {d.year}"


def fecha_movil(d):
    """Fecha corta para la barra de arriba en el móvil: («Jue», «10 dic»)."""
    d = to_dt(d).astimezone(BOG)
    return DIAS[d.weekday()][:3].capitalize(), f"{d.day} {MESES[d.month-1][:3]}"


def fecha_corta(d):
    d = to_dt(d).astimezone(BOG)
    return f"{d.day} de {MESES[d.month-1][:3]} · {d:%H:%M}"


def hora(d):
    return to_dt(d).astimezone(BOG).strftime("%H:%M")


def iso(d):
    return to_dt(d).isoformat()


def miles(n, dec=0):
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

def bolsas_franja(markets, now):
    """Bolsas del mundo para la franja de arriba (pedido del dueño, 10 dic. 2026). Si los datos tienen
    más de 4 días (fin de semana largo incluido) o no llegaron, no se muestran: mejor nada que un dato viejo."""
    w = (markets or {}).get("world") or {}
    q = w.get("q") or {}
    try:
        if not q or now - datetime.fromisoformat(w["updated"]) > timedelta(days=4):
            return []
    except Exception:
        return []
    out = []
    for i in load_json("bolsas.json", {}).get("items", []):
        d = q.get(i["sym"])
        if not d:
            continue
        p = d["p"] / i.get("div", 1)
        ch = d.get("ch", 0.0)
        out.append({"k": i["k"], "g": i.get("g", ""), "v": (i.get("pre", "") + miles(p, i.get("dec", 0)) + i.get("suf", "")).strip(),
                    "pct": miles(abs(ch), 2) + " %", "cls": "up" if ch > 0.004 else ("dn" if ch < -0.004 else "eq"),
                    "flecha": "▲" if ch > 0.004 else ("▼" if ch < -0.004 else "="),
                    "nota": i.get("nota", ""), "fuente": i.get("fuente", ""), "url": i.get("url", "")})
    return out



BOLSA_GRUPOS = [("colombia", "Colombia: dólar, euro y Ecopetrol"), ("eeuu", "Estados Unidos"), ("europa", "Europa"),
                ("asia", "Asia"), ("materias", "Materias primas: petróleo, café y oro"), ("empresas", "Grandes empresas")]


def bolsa_pagina(markets, now, ms):
    """Página /bolsa/ (pedido del dueño, 12 dic. 2026, 07:11-07:12: «una sección… de bolsa de trading… quizás mejor en
    secciones»). Usa los mismos datos de la franja: si tienen más de 4 días, no se muestran."""
    franja = bolsas_franja(markets, now)
    g = {k: [] for k, _ in BOLSA_GRUPOS}
    m = markets or {}
    if (m.get("trm") or {}).get("value"):
        s = (ms or {}).get("trm") or {}
        g["colombia"].append({"k": "Dólar (TRM)", "v": "$" + miles(m["trm"]["value"], 2), "pct": "", "nota": s.get("nota", "Precio oficial del dólar de hoy."),
                              "fuente": s.get("fuente", "Superintendencia Financiera"), "url": s.get("url", "")})
        usd = ((m.get("ecb") or {}).get("rates") or {}).get("USD")
        if usd:
            s = (ms or {}).get("euro") or {}
            g["colombia"].append({"k": "Euro", "v": "$" + miles(m["trm"]["value"] * usd, 0), "pct": "", "nota": s.get("nota", "Cuántos pesos vale un euro, con el dólar de hoy."),
                                  "fuente": s.get("fuente", "Banco Central Europeo"), "url": s.get("url", "")})
    for b in franja:
        g.setdefault(b.get("g") or "empresas", []).append(b)
    grupos = [{"id": k, "name": n, "lista": g[k]} for k, n in BOLSA_GRUPOS if g.get(k)]
    upd = ""
    try:
        upd = fecha_corta(((m.get("world") or {}).get("updated")) or "") if franja else ""
    except Exception:
        upd = ""
    return {"grupos": grupos, "hay_bolsas": bool(franja), "upd": upd, "finde": now.astimezone(BOG).weekday() >= 5}


# ── El boletín de la mañana (/boletin/) ──────────────────────────────────────────────────────────────────────────
# Pedido del dueño (12 dic. 2026, 09:57: «Falta un boletín»; eligió «Boletín del día en la web» y «Cada mañana, 6:30»).
# Lo más importante de las últimas 24 horas, de 6:30 a 6:30, en pocos minutos. Sale solo: cada día, a las 6:30, empieza
# el boletín nuevo con las noticias propias y las de «Al minuto» de esa ventana. Si la pasada de las 6:00 de «Al minuto»
# deja data/boletin/AAAA-MM-DD.json (el día de hoy), se suman el saludo y «Lo que pasa hoy». No pide datos a nadie.
BOLETIN_HORA = (6, 30)


def boletin_fecha(now):
    """Fecha del boletín vigente: el de hoy desde las 6:30; antes, el de ayer."""
    n = now.astimezone(BOG)
    d = n.date()
    if (n.hour, n.minute) < BOLETIN_HORA:
        d -= timedelta(days=1)
    return d


def boletin_ventana(d):
    fin = datetime(d.year, d.month, d.day, BOLETIN_HORA[0], BOLETIN_HORA[1], tzinfo=BOG)
    return fin - timedelta(days=1), fin


def boletin_datos(d, arts_co, arts_int, breves, sabias_items, extra, clima, markets, ms, actual):
    ini, fin = boletin_ventana(d)
    en = lambda t: ini < t.astimezone(BOG) <= fin   # lo publicado a las 6:30 en punto ya entra en el boletín de ese día
    co = [a for a in arts_co if en(a["date"])]
    mu = [a for a in arts_int if en(a["date"]) and a not in co]
    primero = (next((a for a in co if a.get("featured")), None) or next((a for a in co if a.get("segunda")), None)
               or next((a for a in co if a.get("imperdible")), None)
               or (co[0] if co else (mu[0] if mu else None)))
    co = [a for a in co if a is not primero][:6]
    mu = [a for a in mu if a is not primero][:6]
    brs = [b for b in breves if en(b["_h"])][:8]
    # La hora corta del boletín («Ayer · 21:05» o «Hoy · 06:19»), contada desde el día del boletín, no desde hoy
    brs = [dict(b, cuando_b=(("Hoy" if b["_h"].date() == d else "Ayer") + f" · {b['_h']:%H:%M}")) for b in brs]
    ex = extra if isinstance(extra, dict) and extra.get("fecha") == d.isoformat() else {}
    agenda = []
    for h in (ex.get("hoy") or [])[:6]:
        if not isinstance(h, dict) or not str(h.get("texto") or "").strip():
            continue
        f = h.get("fuente")
        f = [str(f[0]), str(f[1])] if isinstance(f, (list, tuple)) and len(f) == 2 and str(f[1]).startswith("http") else None
        agenda.append({"hora": str(h.get("hora") or "").strip(), "texto": str(h["texto"]).strip(), "fuente": f})
    saludo = str(ex.get("saludo") or "").strip()
    sab = None
    if sabias_items:
        sab = sabias_items[d.toordinal() % len(sabias_items)]
    tiempo, dinero = [], []
    if actual:
        if clima and clima.get("portada"):
            tiempo = clima["portada"][:5]
        m = markets or {}
        if (m.get("trm") or {}).get("value"):
            s = (ms or {}).get("trm") or {}
            dinero.append({"k": "Dólar (TRM)", "v": "$" + miles(m["trm"]["value"], 2), "fuente": s.get("fuente", "Superintendencia Financiera"), "url": s.get("url", "")})
            usd = ((m.get("ecb") or {}).get("rates") or {}).get("USD")
            if usd:
                s = (ms or {}).get("euro") or {}
                dinero.append({"k": "Euro", "v": "$" + miles(m["trm"]["value"] * usd, 0), "fuente": s.get("fuente", "Banco Central Europeo"), "url": s.get("url", "")})
    secs = []
    if primero: secs.append(("lo-primero", "Lo primero"))
    if co: secs.append(("colombia", "Colombia"))
    if mu: secs.append(("mundo", "El mundo"))
    if brs: secs.append(("al-minuto", "Al minuto: lo más reciente"))
    if tiempo or dinero or agenda: secs.append(("para-hoy", "Para hoy"))
    if sab: secs.append(("sabias", "¿Sabías que…?"))
    num = {k: i + 1 for i, (k, _) in enumerate(secs)}
    # Minutos de lectura: lo que se ve en la página, a unas 180 palabras por minuto
    txt = " ".join([saludo] + [a.get("title", "") + " " + " ".join(a.get("simple") or []) for a in ([primero] if primero else [])]
                   + [a.get("title", "") + " " + ((a.get("simple") or [""])[0]) for a in co + mu]
                   + [b.get("titular", "") for b in brs] + [h.get("texto", "") for h in agenda] + [(sab or {}).get("text", "")])
    mins = max(3, min(8, round(len(txt.split()) / 180) + 2))
    f_txt = f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month-1]} de {d.year}"
    return {"fecha": d, "fecha_iso": d.isoformat(), "fecha_txt": f_txt, "actual": actual, "primero": primero, "co": co, "mu": mu,
            "breves": brs, "agenda": agenda, "saludo": saludo, "sab": sab, "tiempo": tiempo, "dinero": dinero,
            "secs": secs, "num": num, "min": mins, "hay": bool(primero or brs),
            "url": f"/boletin/{d.isoformat()}/", "ini": ini, "fin": fin,
            "ventana_txt": f"desde las 6:30 del {DIAS[ini.weekday()]} {ini.day} hasta las 6:30 del {DIAS[fin.weekday()]} {fin.day} de {MESES[fin.month-1]}"}


MD = markdown.Markdown(extensions=["extra", "sane_lists", "smarty"], extension_configs={"smarty": {"substitutions": {"left-double-quote": "«", "right-double-quote": "»"}}})


def render_md(text):
    MD.reset()
    h = MD.convert(text or "")
    # Bloques especiales: > [!dato] ... -> caja destacada
    h = re.sub(r"<blockquote>\s*<p>\[!(dato|clave|pregunta|respuesta|arreglo)\]\s*", lambda m: f'<blockquote class="box box-{m.group(1)}"><p>', h)
    # Las tablas van en una caja que se puede deslizar: en el teléfono, una tabla ancha se salía de la pantalla
    # y se cortaba por la derecha (revisión del 11 dic. 2026).
    h = re.sub(r"<table>(.*?)</table>", lambda m: '<div class="table-wrap"><table>' + m.group(1) + '</table></div>', h, flags=re.S)
    return h


def load_articles():
    arts = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "articles", "*.md"))):
        raw = open(path, encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m:
            print("Sin cabecera:", path, file=sys.stderr)
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        if fm.get("draft"):
            continue
        a = dict(fm)
        a["body_md"] = m.group(2)
        a["body"] = render_md(m.group(2))
        a.setdefault("slug", os.path.splitext(os.path.basename(path))[0])
        a.setdefault("section", "colombia")
        a.setdefault("author", "Redacción Blanc")
        a["date"] = to_dt(a["date"])
        a["updated"] = to_dt(a.get("updated", a["date"]))
        a["sections_all"] = [a["section"]] + [s for s in a.get("also", []) if s != a["section"]]
        a["url"] = a.get("url") or f"/{a['section']}/{a['slug']}/"
        a["abs_url"] = BASE + a["url"]
        a["og"] = f"/og/{a['slug']}-v{OG_V}.png"
        words = len(re.findall(r"\w+", m.group(2)))
        a["read_min"] = max(2, round(words / 220))
        a.setdefault("description", a.get("dek", "")[:300])
        arts.append(a)
    arts.sort(key=lambda x: x["date"], reverse=True)
    return arts


def load_pages():
    pages = []
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "pages", "*.md"))):
        raw = open(path, encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        fm = yaml.safe_load(m.group(1)) or {}
        fm["body"] = render_md(m.group(2))
        fm["url"] = f"/{fm['slug']}/"
        pages.append(fm)
    return pages


OG_V = "4"


def make_og(a, fonts_dir, out_path, generic=False):
    """Imagen para compartir (WhatsApp, X, Facebook): 1200x630, blanca y sobria."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return False
    W, H = 1200, 630
    INK, INK2, RED, MUTED = (19, 28, 40), (43, 55, 71), (200, 64, 42), (93, 104, 120)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    def F(name, size, var=None):
        try:
            f = ImageFont.truetype(os.path.join(fonts_dir, name), size)
            if var:
                try:
                    f.set_variation_by_name(var)
                except Exception:
                    pass
            return f
        except Exception:
            return ImageFont.load_default()

    def spaced(text, font, cx, y, track, fill):
        widths = [d.textlength(ch, font=font) for ch in text]
        total = sum(widths) + track * (len(text) - 1)
        x = cx - total / 2
        for ch, w in zip(text, widths):
            d.text((x, y), ch, font=font, fill=fill)
            x += w + track

    def wrap(text, font, maxw):
        words, lines, cur = text.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= maxw:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def band(left, right):
        d.rectangle([0, H - 84, W, H], fill=INK)
        flag = [(242, 194, 48), (31, 78, 156), (200, 32, 47)]
        d.rectangle([0, H - 90, W // 2, H - 84], fill=flag[0])
        d.rectangle([W // 2, H - 90, W * 3 // 4, H - 84], fill=flag[1])
        d.rectangle([W * 3 // 4, H - 90, W, H - 84], fill=flag[2])
        fb = F("LiberationSans-Bold.ttf", 21)
        fr = F("LiberationSans-Regular.ttf", 22)
        d.text((56, H - 56), left, font=fb, fill=(255, 255, 255))
        rw = d.textlength(right, font=fr)
        d.text((W - 56 - rw, H - 56), right, font=fr, fill=(190, 200, 212))

    d.rectangle([0, 0, W, 8], fill=RED)
    serif = "FreeSerifBold.ttf"

    if generic:
        fm = F(serif, 200)
        word = "BLANC"
        bb = d.textbbox((0, 0), word, font=fm)
        ww, hh = bb[2] - bb[0], bb[3] - bb[1]
        sq = 26
        x0 = (W - ww - sq - 16) / 2 - bb[0]
        y0 = 150 - bb[1]
        d.text((x0, y0), word, font=fm, fill=INK)
        sx = x0 + bb[2] + 14
        d.rectangle([sx, y0 + bb[3] - sq, sx + sq, y0 + bb[3]], fill=RED)
        spaced("INTERNATIONAL", F("LiberationSans-Bold.ttf", 25), W / 2, 150 + hh + 26, 13, INK)
        d.rectangle([W / 2 - 50, 150 + hh + 90, W / 2 + 50, 150 + hh + 92], fill=INK)
        ft = F("Lora-Italic-Variable.ttf", 30)
        tag = a.get("title", "")
        for i, ln in enumerate(wrap(tag, ft, 980)[:2]):
            lw = d.textlength(ln, font=ft)
            d.text(((W - lw) / 2, 150 + hh + 110 + i * 40), ln, font=ft, fill=INK2)
        band("NOTICIAS DE COLOMBIA Y DEL MUNDO · MINUTO A MINUTO", "blancinternational.co")
    else:
        # Cabecera
        fl = F(serif, 54)
        bb = d.textbbox((0, 0), "BLANC", font=fl)
        d.text((56 - bb[0], 40 - bb[1]), "BLANC", font=fl, fill=INK)
        sx = 56 + (bb[2] - bb[0]) + 8
        d.rectangle([sx, 40 + (bb[3] - bb[1]) - 11, sx + 11, 40 + (bb[3] - bb[1])], fill=RED)
        d.text((58, 40 + (bb[3] - bb[1]) + 10), "I N T E R N A T I O N A L", font=F("LiberationSans-Bold.ttf", 12), fill=INK)
        sec = SECTIONS.get(a.get("section", ""), {}).get("name", "").upper()
        fs = F("LiberationSans-Bold.ttf", 20)
        sw = d.textlength(sec, font=fs)
        d.text((W - 56 - sw, 52), sec, font=fs, fill=RED)
        d.rectangle([56, 128, W - 56, 130], fill=INK)
        cover = a.get("cover") or {}
        has_fig = bool(cover.get("number"))
        text_w = 700 if has_fig else W - 112
        # Titular ajustado
        title = a.get("title", "")
        for size in (62, 56, 50, 46, 42, 38):
            ft = F("Lora-Variable.ttf", size, "Bold")
            lines = wrap(title, ft, text_w)
            if len(lines) <= 5 and len(lines) * size * 1.18 <= 330:
                break
        lines = lines[:5]
        y = 160
        for ln in lines:
            d.text((56, y), ln, font=ft, fill=INK)
            y += int(size * 1.18)
        if has_fig:
            bx0, by0, bx1, by1 = 790, 160, W - 56, 470
            d.rectangle([bx0, by0, bx1, by1], fill=INK)
            d.rectangle([bx0, by0, bx0 + 6, by1], fill=RED)
            num = str(cover["number"])
            for ns in (84, 76, 68, 60, 52, 46, 40):
                fnum = F(serif, ns)
                if d.textlength(num, font=fnum) <= (bx1 - bx0 - 50):
                    break
            d.text((bx0 + 28, by0 + 48), num, font=fnum, fill=(255, 255, 255))
            fu = F("LiberationSans-Regular.ttf", 22)
            uy = by0 + 48 + ns + 26
            for ln in wrap(str(cover.get("unit", "")), fu, bx1 - bx0 - 56)[:4]:
                d.text((bx0 + 28, uy), ln, font=fu, fill=(205, 213, 224))
                uy += 30
        kicker = (a.get("kicker") or "").upper()
        band(kicker[:60], "blancinternational.co")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    return True


SEO_TITLES = {
    "politica": "Política de Colombia hoy: Congreso, Gobierno y elecciones",
    "mundo": "Noticias del mundo hoy: lo que pasa en cada país",
    "economia": "Economía y bolsa: dólar, TRM, bancos y bolsillo",
    "deportes": "Deportes: Selección Colombia, fútbol y ciclismo",
    "tecnologia": "Tecnología: inteligencia artificial, internet y seguridad",
    "ciencia": "Ciencia y avances: descubrimientos, salud y espacio",
    "curiosidades": "Curiosidades: datos sorprendentes y verificados",
    "cultura": "Cultura: libros, cine, música y arte",
}


# ---------- El tiempo (pedido del dueño, 11 dic. 2026: «un diario siempre da el pronóstico del tiempo»)
# Códigos del tiempo de la Organización Meteorológica Mundial, como los entrega Open-Meteo: dibujo y palabra.
CLIMA_COD = {0: ("☀️", "Despejado"), 1: ("🌤️", "Casi despejado"), 2: ("⛅", "Algo nublado"), 3: ("☁️", "Nublado"),
             45: ("🌫️", "Niebla"), 48: ("🌫️", "Niebla"),
             51: ("🌦️", "Llovizna"), 53: ("🌦️", "Llovizna"), 55: ("🌦️", "Llovizna fuerte"), 56: ("🌦️", "Llovizna"), 57: ("🌦️", "Llovizna fuerte"),
             61: ("🌧️", "Lluvia ligera"), 63: ("🌧️", "Lluvia"), 65: ("🌧️", "Lluvia fuerte"), 66: ("🌧️", "Lluvia"), 67: ("🌧️", "Lluvia fuerte"),
             71: ("❄️", "Nieve"), 73: ("❄️", "Nieve"), 75: ("❄️", "Nieve"), 77: ("❄️", "Nieve"), 85: ("❄️", "Nieve"), 86: ("❄️", "Nieve"),
             80: ("🌦️", "Chubascos"), 81: ("🌧️", "Aguaceros"), 82: ("⛈️", "Aguaceros fuertes"),
             95: ("⛈️", "Tormenta"), 96: ("⛈️", "Tormenta con granizo"), 99: ("⛈️", "Tormenta con granizo")}


def prepara_clima(raw, now):
    """El pronóstico listo para las plantillas. Devuelve None si no hay datos o si tienen más de 36 horas:
    mejor no mostrar nada que mostrar un pronóstico viejo."""
    try:
        upd = datetime.fromisoformat(raw["updated"])
    except Exception:
        return None
    if now - upd > timedelta(hours=36):
        return None
    hoy = now.date()
    out = []
    for c in raw.get("ciudades", []):
        dias = []
        for d in c.get("dias", []):
            try:
                f = date.fromisoformat(d["fecha"])
            except Exception:
                continue
            if f < hoy:
                continue
            n = (f - hoy).days
            ico, txt = CLIMA_COD.get(d.get("codigo"), ("🌡️", ""))
            ll = d.get("lluvia")
            dias.append({"cuando": "Hoy" if n == 0 else ("Mañana" if n == 1 else DIAS[f.weekday()].capitalize()),
                         "fecha": f"{f.day} de {MESES[f.month-1]}", "max": d.get("max"), "min": d.get("min"),
                         "lluvia": int(round(ll)) if isinstance(ll, (int, float)) else None, "ico": ico, "txt": txt})
        if dias and dias[0]["cuando"] == "Hoy":
            out.append({"slug": c["slug"], "nombre": c["nombre"], "portada": bool(c.get("portada")), "hoy": dias[0], "sig": dias[1:4]})
    if not out:
        return None
    return {"ciudades": out, "portada": [c for c in out if c["portada"]][:5], "actualizado": fecha_corta(upd.isoformat())}


# Descripción del diario para Google y el RSS. Va aquí porque config.json no se toca y la suya aún dice «minuto a minuto».
DESC_SITIO = ("Diario hecho en Colombia: investigaciones, las cuentas de la plata pública, memoria de la corrupción "
              "y cómo se arregla. Noticias propias, con datos verificados y en lenguaje sencillo.")


def main():
    now = datetime.now(BOG)
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), os.path.join(OUT, "static"))
    for f in glob.glob(os.path.join(ROOT, "root", "*")):
        if os.path.isdir(f):
            shutil.copytree(f, os.path.join(OUT, os.path.basename(f)))
        else:
            shutil.copy(f, OUT)
    # La página del movimiento (root/la-gran-colombia/) tiene diseño propio: solo se le pasa la
    # conexión pública de Supabase para contar compromisos y respuestas, sin datos personales.
    lgc = os.path.join(OUT, "la-gran-colombia", "index.html")
    if os.path.exists(lgc):
        t = open(lgc, encoding="utf-8").read()
        sbp = {k: v for k, v in cfg.get("supabase", {}).items() if k in ("url", "anon_key")}
        t = t.replace("/*BLANC_SB*/{}", json.dumps(sbp))
        open(lgc, "w", encoding="utf-8").write(t)

    articles = load_articles()
    # Fotos (las descarga scripts/photos.py en GitHub Actions)
    pman = os.path.join(ROOT, "static", "img", "photos.json")
    photos = json.load(open(pman, encoding="utf-8")) if os.path.exists(pman) else {}
    for a in articles:
        ph = photos.get(a["slug"])
        if ph and os.path.exists(os.path.join(ROOT, "static", "img", f"{a['slug']}-1600.webp")):
            base = f"/static/img/{a['slug']}"
            # La dirección lleva una marca de la foto (queja del dueño, 11 dic. 2026: «sigue duplicado»): al cambiar
            # la foto de una noticia, el teléfono seguía mostrando la anterior porque la dirección era la misma.
            import hashlib as _hl
            _v = "?v=" + _hl.md5((ph.get("commons") or "").encode("utf-8")).hexdigest()[:6]
            a["photo"] = dict(ph, src=f"{base}-1024.webp{_v}", big=f"{base}-1600.webp{_v}", small=f"{base}-640.webp{_v}",
                              srcset=f"{base}-640.webp{_v} 640w, {base}-1024.webp{_v} 1024w, {base}-1600.webp{_v} 1600w")
    # Temas: páginas que reúnen todo lo publicado sobre un mismo asunto (ayudan a posicionar en Google)
    TEMAS = load_json("temas.json", {}).get("temas", {})
    by_tema = {}
    for a in articles:
        for t in a.get("temas") or []:
            if t in TEMAS:
                by_tema.setdefault(t, []).append(a)
    by_tema = {t: arts for t, arts in by_tema.items() if len(arts) >= 2}
    for a in articles:
        a["temas_info"] = [{"slug": t, "name": TEMAS[t]["name"]} for t in (a.get("temas") or []) if t in by_tema]
    pages = load_pages()
    # Sin noticias de otros medios (dueño, 11 dic. 2026, 10:21: «Lo de las noticias esas minuto a minuto, quítalo.
    # No quiero que tengamos noticias de otros diarios»). El diario solo publica noticias propias: aunque exista
    # un data/live.json viejo, no se usa.
    live = {"items": [], "updated": None}
    markets = load_json("markets.json", {})
    clima_raw = load_json("clima_live.json", {})
    clima = prepara_clima(clima_raw, now) if clima_raw else None
    comments = load_json("comments.json", {"by_slug": {}}).get("by_slug", {})
    casos = load_json("casos.json", {"casos": []})
    latam = load_json("latam_gdp.json", {})
    sabias = load_json("sabias.json", {"items": []})
    # «¿Cómo se arregla?»: fichas de lo que funcionó en otros países (data/arreglos.json)
    arreglos = load_json("arreglos.json", {"items": [], "categorias": []})
    _top = arreglos.get("portada") or []
    arreglos_top = [i for k in _top for i in arreglos.get("items", []) if i["id"] == k] or arreglos.get("items", [])[:3]
    # «¿Cómo se arregla?» viva: cada ficha sabe qué noticias del diario la enlazan. Así la portada y la
    # sección cambian solas con cada noticia nueva, sin inventar nada (pedido del dueño, 10 dic. 2026).
    _ids = {i["id"] for i in arreglos.get("items", [])}
    _fix_news = {}
    for _a in sorted(articles, key=lambda x: x["date"], reverse=True):
        if _a["slug"] == "como-se-arregla":
            continue
        _found = set(re.findall(r"/colombia/como-se-arregla/#([a-z0-9-]+)", _a.get("body_md", "")))
        for _it in arreglos.get("items", []):
            _nb = _it.get("nota_blanc")
            if _nb and _nb[1].strip("/").split("/")[-1] == _a["slug"]:
                _found.add(_it["id"])
        for _fid in _found & _ids:
            _fix_news.setdefault(_fid, []).append(_a)
    for _it in arreglos.get("items", []):
        _it["news"] = _fix_news.get(_it["id"], [])[:3]
    fix_recent = sorted([(_it["news"][0], _it) for _it in arreglos.get("items", []) if _it["news"]],
                        key=lambda x: x[0]["date"], reverse=True)
    _live = [_it for _, _it in fix_recent][:3]
    arreglos_top = _live + [i for i in arreglos_top if i not in _live]

    items = live.get("items", [])
    for it in items:
        it["hora"] = hora(it["date"])
    live_by = {}
    for it in items:
        live_by.setdefault(it["section"], []).append(it)
        if it.get("country") == "co" and it["section"] != "colombia":
            live_by.setdefault("colombia", []).append(it)
    live_co = [i for i in items if i.get("country") == "co" or i["section"] == "colombia"]

    # Dos ediciones bien separadas: Colombia es Colombia e Internacional es internacional.
    # Una noticia es de Colombia si su sección es Colombia o Política, o si lleva «colombia» en `also`.
    # Es internacional si no es de Colombia, o si además lleva «mundo» (sale en las dos ediciones).
    for a in articles:
        a["ed_co"] = a["section"] in ("colombia", "politica") or "colombia" in a["sections_all"]
        a["ed_int"] = (not a["ed_co"]) or "mundo" in a["sections_all"]
        a["ed"] = "co" if a["ed_co"] else "int"
    arts_co = [a for a in articles if a["ed_co"]]
    arts_int = [a for a in articles if a["ed_int"]]

    # «Lo que hay que saber» (pedido del dueño, 10 dic. 2026): guías fijas por temas (servicios, transporte,
    # bolsillo…) que no se pierden entre las noticias del día. Una noticia entra con `saber: <tema>`
    # (temas en data/saber.json), `saber_t` (título corto) y `saber_orden` (1 = la primera de su tema).
    SABER = load_json("saber.json", {"temas": []})
    _scat = {c["id"]: c for c in SABER.get("temas", [])}
    for a in articles:
        if a.get("saber") and a["saber"] not in _scat:
            sys.exit(f"«saber: {a['saber']}» no existe en data/saber.json ({a['slug']})")
    saber_cats = []
    for c in SABER.get("temas", []):
        _arts = sorted([a for a in articles if a.get("saber") == c["id"]],
                       key=lambda x: (x.get("saber_orden", 99), -x["updated"].timestamp()))
        if _arts:
            saber_cats.append(dict(c, arts=_arts))
            for a in _arts:
                a["saber_info"] = {"id": c["id"], "name": c["name"]}
    saber_all = [a for c in saber_cats for a in c["arts"]]

    # «Imperdibles» (pedido del dueño, 10 dic. 2026: «las noticias escandalosas… que la gente pueda ver enseguida
    # y que queden para siempre en una sección después de ser noticia en portada»). Una noticia entra con
    # `imperdible: true` y `imperdible_t` (título corto). La más nueva sale primero; `imperdible_orden` la sube.
    imperdibles = sorted([a for a in articles if a.get("imperdible")],
                         key=lambda x: (x.get("imperdible_orden", 99), -x["date"].timestamp()))

    # La pregunta de la portada (dueño, 11 dic. 2026: «empezaría todo con datos interesantes… hazle una pregunta
    # y que salgan las respuestas»): el «adivina» de una investigación, una distinta cada día.
    _con_q = [a for a in imperdibles if a.get("adivina") and a["adivina"].get("opciones")]
    inv_q = _con_q[now.timetuple().tm_yday % len(_con_q)] if _con_q else None

    def live_es_co(i):
        return i.get("country") == "co" or i["section"] == "colombia"

    live_int = [i for i in items if not live_es_co(i)]
    live_by_co, live_by_int = {}, {}
    for it in items:
        (live_by_co if live_es_co(it) else live_by_int).setdefault(it["section"], []).append(it)
    co_feed_secs = set()   # ya no hay titulares de otros medios: una sección sale en el menú solo si tiene noticias propias

    def has_co(slug):
        """¿La sección tiene contenido de Colombia (noticias propias o titulares de medios colombianos)?"""
        return slug in ("colombia", "politica") or slug in co_feed_secs or any(slug in a["sections_all"] for a in arts_co)

    def sec_url(slug, ed):
        """Adónde vuelve una noticia. La edición Internacional no tiene secciones: todo va a /internacional/."""
        if ed == "int":
            return "/internacional/"
        return "/colombia/" if slug == "mundo" else f"/{slug}/"

    for a in articles:
        a["section_url"] = sec_url(a["section"], a["ed"])
    nav_co = [dict(s, url=f"/{s['slug']}/") for s in cfg["sections"] if s["slug"] != "mundo" and has_co(s["slug"])]

    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")), autoescape=select_autoescape(["html", "xml"]))
    env.filters.update(fecha_larga=fecha_larga, fecha_corta=fecha_corta, hora=hora, iso=iso, miles=miles,
                       tojson_safe=lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/"))
    public_cfg = {"base": BASE, "supabase": cfg.get("supabase", {}), "site": cfg["site_name"]}
    # Velocidad: CSS en línea (sin petición extra) y fuentes servidas desde el propio dominio
    css = open(os.path.join(ROOT, "static", "style.css"), encoding="utf-8").read()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s*\n\s*", "", css)
    css = re.sub(r"\s*([{};:,>])\s*", r"\1", css).replace(";}", "}")
    fonts_css, fonts_preload = "", []
    fdir = os.path.join(ROOT, "static", "fonts")
    finfo = json.load(open(os.path.join(fdir, "fonts.json"))) if os.path.exists(os.path.join(fdir, "fonts.json")) else {}
    if finfo.get("ok") and os.path.exists(os.path.join(fdir, "fonts.css")):
        fonts_css = re.sub(r"\s*\n\s*", "", open(os.path.join(fdir, "fonts.css"), encoding="utf-8").read())
        fonts_css = fonts_css.replace("font-display: swap", "font-display: optional").replace("font-display:swap", "font-display:optional")
        fonts_preload = []
        for blk in re.findall(r"@font-face\s*\{[^}]*\}", fonts_css):
            fam = re.search(r"font-family:\s*'([^']+)'", blk)
            sty = re.search(r"font-style:\s*(\w+)", blk)
            url = re.search(r"url\((/static/fonts/[^)]+)\)", blk)
            latin = "U+0000-00FF" in blk
            if fam and sty and url and latin and sty.group(1) == "normal" and fam.group(1) in ("Inter", "Newsreader", "Playfair Display"):
                if url.group(1) not in fonts_preload:
                    fonts_preload.append(url.group(1))
    # Última hora (pedido del dueño, 10 dic. 2026): la noticia con `ultima_hora: true` sale en una franja roja
    # arriba de todas las páginas de su edición durante 12 horas (o hasta `ultima_hora_hasta`). Solo una a la vez.
    breaking = None
    for _a in sorted(articles, key=lambda x: x["date"], reverse=True):
        if not _a.get("ultima_hora"):
            continue
        _hasta = to_dt(_a["ultima_hora_hasta"]) if _a.get("ultima_hora_hasta") else _a["date"] + timedelta(hours=12)
        if _a["date"] <= now <= _hasta:
            _a["uh_until"] = _hasta.isoformat()
            breaking = {"title": _a.get("ultima_hora_texto") or _a["title"], "url": _a["url"], "until": _a["uh_until"],
                        "co": bool(_a.get("ed_co")), "int": bool(_a.get("ed_int"))}
        break
    # Huella de la edición: cambia solo si cambia el contenido (noticias, páginas, plantillas, estilos, datos propios),
    # no con el dólar, las bolsas o el tiempo. La app la compara para ponerse al día sola (dueño, 11 dic. 2026, 11:27).
    import hashlib as _hl2
    _h = _hl2.sha1()
    _vol = {"live.json", "markets.json", "clima_live.json", "oficial.json", "feeds.json"}
    for _base in ("content", "templates", "data", "root", "static"):
        for _dp, _dn, _fn in sorted(os.walk(os.path.join(ROOT, _base))):
            _dn.sort()
            for _f in sorted(_fn):
                if _f in _vol or _f.endswith((".mp4", ".jpg", ".jpeg", ".png", ".webp", ".woff2")): continue
                _p = os.path.join(_dp, _f); _h.update(os.path.relpath(_p, ROOT).encode()); _h.update(open(_p, "rb").read())
    ed_id = _h.hexdigest()[:12]
    # «Al minuto» (dueño, 11 dic. 2026: «noticias minuto a minuto, propias nuestras»): noticias cortas escritas por la
    # redacción, con sus fuentes, en data/breves.json. Nada con hora futura; la más nueva primero.
    breves = []
    for _b in load_json("breves.json", {}).get("items", []):
        try:
            _h = to_dt(_b["hora"]).astimezone(BOG)
        except Exception:
            continue
        if _h > now + timedelta(minutes=5) or not _b.get("titular") or not _b.get("fuentes"):
            continue
        _d = (now.date() - _h.date()).days
        _cuando = ("Hoy" if _d == 0 else "Ayer" if _d == 1 else f"{_h.day} de {MESES[_h.month-1][:3]}") + f" · {_h:%H:%M}"
        breves.append(dict(_b, _h=_h, cuando=_cuando, hora_iso=_h.isoformat()))
    breves.sort(key=lambda b: b["_h"], reverse=True)
    breves_co = [b for b in breves if b.get("ed") == "co"]
    breves_int = [b for b in breves if b.get("ed") == "int"]
    common = dict(cfg=cfg, sections=cfg["sections"], base=BASE, now=now, today=fecha_larga(now),
                  today_dow=fecha_movil(now)[0], today_short=fecha_movil(now)[1],
                  markets=markets, clima=clima, public_cfg=public_cfg, live_updated=live.get("updated"),
                  build_id=now.strftime("%Y%m%d%H%M"), ed_id=ed_id, inline_css=css, fonts_css=fonts_css,
                  fonts_preload=fonts_preload, fonts_url=cfg.get("fonts_url", ""),
                  robots="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1",
                  arreglos=arreglos, arreglos_top=arreglos_top[:3], fix_recent=fix_recent[:6],
                  indicadores=load_json("indicadores.json", {}).get("items", []), bolsas=bolsas_franja(markets, now),
                  mercados_src=load_json("indicadores.json", {}).get("mercados", {}),
                  ed="co", nav_co=nav_co, nav_on="", breaking=breaking, saber_cats=saber_cats,
                  imperdibles=imperdibles, inv_q=inv_q, breves_co=breves_co, breves_int=breves_int)

    def by_section(slug):
        return [a for a in articles if slug in a["sections_all"]]

    def write(url, tpl, **ctx):
        path = os.path.join(OUT, url.strip("/"), "index.html") if url.endswith("/") else os.path.join(OUT, url.strip("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        page_ctx = dict(common)
        page_ctx.update(ctx)
        _t = page_ctx.get("title") or ""
        if _t.endswith(" · Blanc International") and len(_t) > 65:
            page_ctx["title"] = _t[: -len(" · Blanc International")]
        page_ctx.setdefault("canonical", BASE + url)
        page_ctx.setdefault("path", url)
        html_out = env.get_template(tpl).render(**page_ctx)
        open(path, "w", encoding="utf-8").write(html_out)

    colombia_arts = by_section("colombia")

    def by_sec_co(slug):
        return [a for a in arts_co if slug in a["sections_all"]]

    def by_sec_int(slug):
        return [a for a in arts_int if slug in a["sections_all"]]

    # Portada de la edición Colombia (la que se abre al entrar)
    featured = [a for a in arts_co if a.get("featured")] or arts_co[:1]
    hero = featured[0] if featured else None
    # La apertura anterior baja a «segunda»: se ve justo debajo de la principal
    segunda = next((a for a in arts_co if a.get("segunda") and a is not hero), None)
    write("/", "home.html", ed="co", hero=hero, segunda=segunda,
          otras=[a for a in arts_co if a is not hero], colombia=by_sec_co("colombia"), live=live_co[:14], live_key="co",
          live_by=live_by_co, by_section=by_sec_co, home_sections=[x for x in nav_co if x["slug"] != "colombia"],
          casos=casos, sabias=sabias,
          title=f"{cfg['site_name']} · Noticias de Colombia y del mundo",
          description=DESC_SITIO)

    # Portada de la edición Internacional: solo lo que pasa fuera de Colombia.
    # No tiene menú ni secciones: todas las noticias van mezcladas, de la más nueva a la más antigua.
    # Máximo 2 días (pedido del dueño, 11 dic. 2026: «máximo noticias de 2 días atrás»): en la portada
    # Internacional solo salen las noticias propias de las últimas 48 horas. Las anteriores quedan en
    # /internacional/todas/. Ya no hay titulares de otros medios debajo (dueño, 11 dic. 2026).
    from datetime import timedelta as _td
    _lim_int = now - _td(hours=48)
    arts_int_rec = [a for a in arts_int if a["date"] >= _lim_int]
    if not arts_int_rec:   # sin titulares de otros medios, la edición no puede quedar vacía: si en 48 horas no hay nada, salen las 3 más nuevas
        arts_int_rec = arts_int[:3]
    featured_i = [a for a in arts_int_rec if a.get("featured") and not a["ed_co"]] or arts_int_rec[:1]
    hero_i = featured_i[0] if featured_i else None
    segunda_i = next((a for a in arts_int_rec if a is not hero_i), None)
    archivo_int = len(arts_int) > len(arts_int_rec)
    write("/internacional/", "home.html", ed="int", hero=hero_i, segunda=segunda_i,
          otras=[a for a in arts_int_rec if a is not hero_i], colombia=[], live=live_int[:40], live_key="int",
          live_by={}, by_section=by_sec_int, home_sections=[], archivo_int=archivo_int, casos=casos, sabias=sabias,
          title="Internacional: noticias del mundo hoy · Blanc International",
          description="Edición internacional de Blanc International: política, economía, ciencia, tecnología y cultura del mundo, "
                      "con datos verificados y en lenguaje sencillo.")
    extra_urls = ["/internacional/"]
    if archivo_int:
        write("/internacional/todas/", "section.html", ed="int",
              section={"slug": "internacional/todas", "url": "/internacional/todas/", "name": "Todas las noticias internacionales",
                       "desc": "Todo lo publicado en la edición Internacional, de lo más nuevo a lo más antiguo.",
                       "kicker": "Edición Internacional",
                       "volver": "/internacional/"},
              articles=arts_int, live=live_int[:40],
              title="Todas las noticias internacionales · Blanc International",
              description="Archivo de la edición Internacional de Blanc International: todas las noticias del mundo, de la más nueva a la más antigua.")
        extra_urls.append("/internacional/todas/")

    def redirige(url, to):
        """Dirección que ya no existe: lleva sola a la nueva (GitHub Pages no tiene redirecciones de servidor)."""
        ruta = os.path.join(OUT, url.strip("/"), "index.html")
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        open(ruta, "w", encoding="utf-8").write(
            '<!DOCTYPE html><html lang="es-CO"><head><meta charset="utf-8"><title>Blanc International</title>'
            f'<link rel="canonical" href="{BASE}{to}"><meta name="robots" content="noindex, follow">'
            f'<meta http-equiv="refresh" content="0; url={to}"></head><body>'
            f'<p><a href="{to}">Continuar en Blanc International</a></p><script>location.replace("{to}")</script></body></html>')

    write("/colombia/", "colombia.html", articles=colombia_arts, live=live_co[:40], casos=casos, sabias=sabias,
          title="Colombia · Política, corrupción, economía y deporte · Blanc International",
          description=SECTIONS["colombia"]["desc"], section=SECTIONS["colombia"])

    # «Lo que hay que saber» se unió a «Imperdibles» (pedido del dueño, 11 dic. 2026: «para hacer la web más corta»).
    redirige("/lo-que-hay-que-saber/", "/investigaciones/#guias")
    # «Imperdibles y guías» pasó a llamarse «Investigaciones» (pedido del dueño, 11 dic. 2026).
    redirige("/imperdibles/", "/investigaciones/")
    redirige("/presidentes/", "/politica/presidentes-de-colombia-desde-1994-lo-que-prometieron-y-lo-que-cumplieron/")  # dirección corta de la sección «Presidentes» del menú (dueño, 11 dic. 2026)
    # Los presidentes, todos juntos en una sola noticia (pedido del dueño, 11 dic. 2026): las dos primeras entregas llevan a su ficha
    redirige("/politica/gobierno-de-ernesto-samper-1994-1998-lo-que-prometio-y-lo-que-cumplio/", "/politica/presidentes-de-colombia-desde-1994-lo-que-prometieron-y-lo-que-cumplieron/#samper")
    redirige("/politica/gobierno-de-andres-pastrana-1998-2002-lo-que-prometio-y-lo-que-cumplio/", "/politica/presidentes-de-colombia-desde-1994-lo-que-prometieron-y-lo-que-cumplieron/#pastrana")

    # Investigaciones por grupos (pedido del dueño, 11 dic. 2026: «ordena las investigaciones para que sea más fácil»)
    _inv = json.load(open(os.path.join(ROOT, "data", "investigaciones.json"), encoding="utf-8"))["grupos"]
    _ids = {g["id"] for g in _inv}
    for x in imperdibles:
        if x.get("imperdible_g") not in _ids:
            raise SystemExit(f"La investigación {x['slug']} no tiene un grupo válido (imperdible_g). Grupos: {sorted(_ids)}")
    inv_grupos = [dict(g, arts=[x for x in imperdibles if x.get("imperdible_g") == g["id"]]) for g in _inv]
    inv_grupos = [g for g in inv_grupos if g["arts"]]
    write("/investigaciones/", "imperdibles.html", nav_on="imperdibles", inv_grupos=inv_grupos,
          title="Investigaciones de Blanc: sueldos del poder, plata pública y guías fáciles · Blanc International",
          description="Las noticias que no se pueden quedar en un día: cuánto ganan los congresistas, cuánto se pierde "
                      "en obras y corrupción y cómo se compara Colombia con otros países. Con cifras verificadas y sus fuentes.")
    extra_urls.append("/investigaciones/")
    # Las dos páginas de «Al minuto»: una por edición, como manda la regla de las ediciones separadas
    write("/al-minuto/", "breves.html", ed="co", items=breves_co[:150], pagina="/al-minuto/",
          title="Al minuto: noticias de Colombia contadas por Blanc · Blanc International",
          description="Las noticias de Colombia de última hora, en pocas palabras y con sus fuentes. Escritas por la redacción de Blanc International.")
    write("/internacional/al-minuto/", "breves.html", ed="int", items=breves_int[:150], pagina="/internacional/al-minuto/",
          title="Al minuto: el mundo contado por Blanc · Blanc International",
          description="Las noticias del mundo de última hora, en pocas palabras y con sus fuentes. Escritas por la redacción de Blanc International.")
    extra_urls += ["/al-minuto/", "/internacional/al-minuto/"]

    secciones_co = []
    for s in cfg["sections"]:
        slug = s["slug"]
        if slug == "colombia":
            continue
        seo = SEO_TITLES.get(slug, s["name"])
        # Solo la edición Colombia tiene secciones. Lo internacional va mezclado en /internacional/:
        # las direcciones antiguas de sus secciones llevan allí.
        if slug != "politica":
            redirige(f"/internacional/{slug}/", "/internacional/")
        if slug == "mundo" or not has_co(slug):
            redirige(f"/{slug}/", "/internacional/")
            continue
        write(f"/{slug}/", "section.html", ed="co", nav_on=slug,
              section=dict(s, kicker="Edición Colombia", live_key=f"co:{slug}"),
              articles=by_sec_co(slug), live=live_by_co.get(slug, [])[:60],
              fijas=[a for a in saber_all if slug in a["sections_all"]][:4],
              title=f"{seo} · Blanc International", description=s["desc"])
        secciones_co.append(slug)

    for t, arts in by_tema.items():
        info = TEMAS[t]
        write(f"/tema/{t}/", "section.html", section={"slug": f"tema/{t}", "name": info["name"], "desc": info["desc"], "label": "Tema"},
              articles=arts, live=[], title=f"{info['name']}: todas las noticias · Blanc International", description=info["desc"])

    quiz = [a for a in articles if a.get("adivina")]
    redirige("/reto/", "/")  # El reto se quitó a pedido del dueño (10 dic. 2026)

    # Ayudas, convocatorias y leyes (pedido del dueño, 10 dic. 2026): guía verificada + avisos oficiales automáticos
    ayudas = load_json("ayudas.json", {"items": [], "portales": [], "verificado": ""})
    oficial = load_json("oficial.json", {"items": [], "updated": None})
    _ofeeds = load_json("oficial_feeds.json", {"feeds": []}).get("feeds", [])
    oficial_regiones = sorted({f["region"] for f in _ofeeds if f.get("region")})
    oficial_upd = ""
    if oficial.get("updated"):
        try:
            _u = datetime.fromisoformat(oficial["updated"]).astimezone(timezone(timedelta(hours=-5)))
            oficial_upd = fecha_corta(_u.isoformat())
        except Exception:
            oficial_upd = ""
    write("/ayudas-y-convocatorias/", "oficial.html", ayudas=ayudas, oficial=oficial, oficial_regiones=oficial_regiones,
          oficial_upd=oficial_upd, title="Ayudas, convocatorias y leyes nuevas en Colombia · Blanc International",
          description="Ayudas del Estado que existen hoy (Renta Ciudadana, Colombia Mayor, subsidios del terremoto, vivienda) y los avisos más nuevos de las entidades públicas: convocatorias, becas, empleo público, leyes y decretos, por región.")
    # El tiempo (pedido del dueño, 11 dic. 2026). Si no hay datos frescos, la página lo dice y manda al IDEAM.
    write("/el-tiempo/", "clima.html", title="El tiempo en Colombia hoy: pronóstico por ciudad · Blanc International",
          description="El pronóstico del tiempo de hoy y de los próximos días en 20 ciudades de Colombia: Bogotá, Medellín, Cali, "
                      "Barranquilla, Cartagena y más. Temperatura máxima y mínima y probabilidad de lluvia.")
    # Bolsa y mercados (pedido del dueño, 12 dic. 2026). Información, no consejos de inversión: la página lo dice.
    _noti_bolsa = sorted([a for a in articles if "mercados" in (a.get("temas") or [])], key=lambda a: a["date"], reverse=True)[:6]
    write("/bolsa/", "bolsa.html", bolsa=bolsa_pagina(markets, now, load_json("indicadores.json", {}).get("mercados", {})),
          noticias_bolsa=_noti_bolsa, nav_on="bolsa",
          title="Bolsa y mercados hoy: Wall Street, Europa, petróleo, café, oro y dólar · Blanc International",
          description="Cómo van hoy las bolsas del mundo (S&P 500, Nasdaq, Dow Jones, DAX, IBEX, Nikkei), el petróleo, el café, "
                      "el oro, el dólar y las grandes empresas, explicado fácil y con la fuente oficial de cada dato.")
    redirige("/mercados/", "/bolsa/")
    redirige("/trading/", "/bolsa/")
    # El boletín de la mañana: /boletin/ es el vigente; cada día tiene su página para compartirlo (/boletin/AAAA-MM-DD/)
    _bd = boletin_fecha(now)
    _bsab = (sabias or {}).get("items", []) if isinstance(sabias, dict) else (sabias or [])
    _bms = load_json("indicadores.json", {}).get("mercados", {})
    _bols = []
    for _k in range(0, 8):
        _dk = _bd - timedelta(days=_k)
        _bx = load_json(f"boletin/{_dk.isoformat()}.json", {})
        _b = boletin_datos(_dk, arts_co, arts_int, breves, _bsab, _bx, clima, markets, _bms, actual=(_k == 0))
        if _k == 0 or _b["hay"]:
            _bols.append(_b)
    _anteriores = [{"url": b["url"], "txt": b["fecha_txt"]} for b in _bols[1:]]
    for _i, _b in enumerate(_bols):
        _tit = f"El boletín del {_b['fecha_txt']}" + " · Blanc International"
        write(_b["url"], "boletin.html", bol=_b, anteriores=_anteriores, robots="noindex, follow", title=_tit,
              description="Lo más importante de Colombia y del mundo en las últimas 24 horas, contado por la redacción de Blanc. Sale cada mañana a las 6:30.")
    write("/boletin/", "boletin.html", bol=_bols[0], anteriores=_anteriores,
          title="El boletín de hoy: lo más importante de Colombia y del mundo · Blanc International",
          description="Cada mañana a las 6:30, lo más importante de las últimas 24 horas en Colombia y en el mundo, en pocos minutos y en lenguaje sencillo. Gratis y para compartir por WhatsApp.")
    redirige("/boletines/", "/boletin/")
    redirige("/newsletter/", "/boletin/")
    # Correcciones a la vista (/correcciones/). Pedido del dueño (12 dic. 2026, al ver lo que tienen los grandes diarios
    # y eligió «Correcciones a la vista»): cada error corregido, con lo que decía, lo que dice ahora, la fecha y la fuente.
    # Sale también al final de la noticia corregida y en el caso de la memoria del saqueo. Datos: data/correcciones.json.
    _cx = []
    for _x in (load_json("correcciones.json", {}).get("items") or []):
        if not isinstance(_x, dict) or not _x.get("id") or not _x.get("decia") or not _x.get("dice") or not _x.get("fecha"):
            print("Aviso: corrección incompleta en data/correcciones.json:", _x.get("id") if isinstance(_x, dict) else _x, file=sys.stderr)
            continue
        _f = to_dt(_x["fecha"]).astimezone(BOG)
        _acl = _x.get("tipo") == "aclaracion"
        # Una cifra no se separa de la palabra que la sigue («5 años», «14 de diciembre»): espacio que no se corta
        _x = dict(_x, **{k: re.sub(r"(\d) (?=\w)", "\\1\u00a0", str(_x[k])) for k in ("titulo", "decia", "dice") if _x.get(k)})
        _cx.append(dict(_x, fecha=_f, fecha_txt=f"{_f.day} de {MESES[_f.month-1]} de {_f.year}, {_f:%H:%M}",
                        fecha_c=f"{_f.day} {MESES[_f.month-1][:3]}. {_f.year}",
                        tipo="aclaracion" if _acl else "correccion", tipo_txt="Aclaración" if _acl else "Corrección",
                        donde=[{"txt": str(w[0]), "url": str(w[1])} for w in (_x.get("donde") or [])
                               if isinstance(w, (list, tuple)) and len(w) == 2],
                        fuentes=[[str(s[0]), str(s[1])] for s in (_x.get("fuentes") or [])
                                 if isinstance(s, (list, tuple)) and len(s) == 2]))
    _cx.sort(key=lambda x: x["fecha"], reverse=True)
    _cx_ids = [x["id"] for x in _cx]
    if len(_cx_ids) != len(set(_cx_ids)):
        sys.exit("ERROR: hay dos correcciones con el mismo id en data/correcciones.json")
    _cx_ruta = {}
    for _x in _cx:
        for _w in _x["donde"]:
            _ruta, _, _anc = _w["url"].partition("#")
            _cx_ruta.setdefault(_ruta, []).append((_x, _anc))
    for _a in articles:
        _a["correcciones"] = []
        for _x, _anc in _cx_ruta.get(_a["url"], []):
            if all(_y["id"] != _x["id"] for _y in _a["correcciones"]):
                _a["correcciones"].append(_x)
    for _c in (casos.get("casos") or []):
        _c["correcciones"] = [_x for _x, _anc in _cx_ruta.get("/colombia/memoria/", []) if _anc == _c.get("id")]
    write("/correcciones/", "correcciones.html", cx=_cx,
          n_cor=sum(1 for x in _cx if x["tipo"] == "correccion"), n_acl=sum(1 for x in _cx if x["tipo"] == "aclaracion"),
          title="Correcciones: cuando nos equivocamos, lo decimos · Blanc International",
          description="Cada error que corrige Blanc International, a la vista: qué decía, qué dice ahora, cuándo lo cambiamos y con qué fuente. Y cómo pedirnos una corrección.")
    redirige("/fe-de-erratas/", "/correcciones/")
    redirige("/erratas/", "/correcciones/")
    redirige("/rectificaciones/", "/correcciones/")
    redirige("/clima/", "/el-tiempo/")
    redirige("/tiempo/", "/el-tiempo/")
    redirige("/ultima-hora/", "/")  # El minuto a minuto se quitó a pedido del dueño (11 dic. 2026): sin noticias de otros medios

    for a in articles:
        misma = arts_co if a["ed"] == "co" else arts_int
        related = [b for b in misma if b is not a and set(b["sections_all"]) & set(a["sections_all"])][:4]
        tpl = a.get("template", "article.html")
        write(a["url"], tpl, a=a, ed=a["ed"], nav_on=a["section"], related=related, comments=comments.get(a["slug"], []),
              casos=casos, latam=latam, sabias=sabias, live=live_co[:12],
              title=f"{a.get('seo_title') or a['title']} · Blanc International", description=a["description"],
              og_image=BASE + a["og"], og_type="article",
              section_name=("Edición Internacional" if a["ed"] == "int" else "Colombia" if a["section"] == "mundo"
                            else SECTIONS.get(a["section"], {}).get("name", a["section"])))

    for p in pages:
        write(p["url"], "page.html", p=p, title=f"{p['title']} · Blanc International", description=p.get("description", ""),
              comments=comments.get(p["slug"], []))

    write("/buscar/", "search.html", title="Buscar · Blanc International", description="Busca en Blanc International.",
          robots="noindex, follow")
    write("/404.html", "404.html", title="Página no encontrada · Blanc International", description="", canonical=BASE + "/",
          robots="noindex, follow")

    # Datos para el navegador
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    json.dump({"items": [], "updated": now.isoformat()}, open(os.path.join(OUT, "data", "live.json"), "w", encoding="utf-8"), ensure_ascii=False)  # vacío: las páginas viejas guardadas en un teléfono no dan error
    json.dump(markets, open(os.path.join(OUT, "data", "markets.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if clima_raw:   # lo lee fetch_live.py en la siguiente publicación, para no pedir el pronóstico más de una vez por hora
        json.dump(clima_raw, open(os.path.join(OUT, "data", "clima.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(oficial, open(os.path.join(OUT, "data", "oficial.json"), "w", encoding="utf-8"), ensure_ascii=False)
    idx = [{"t": a["title"], "d": a.get("dek", ""), "u": a["url"], "s": SECTIONS.get(a["section"], {}).get("name", ""), "f": fecha_corta(a["date"])} for a in articles]
    json.dump(idx, open(os.path.join(OUT, "data", "search.json"), "w", encoding="utf-8"), ensure_ascii=False)

    # Imágenes para compartir
    fonts_dir = os.path.join(ROOT, "assets", "fonts")
    for a in articles:
        make_og(a, fonts_dir, os.path.join(OUT, a["og"].strip("/")))
    make_og({"title": cfg["tagline"]}, fonts_dir, os.path.join(OUT, "og", f"blanc-v{OG_V}.png"), generic=True)

    # Sitemaps
    urls = [("/", now), ("/colombia/", now), ("/la-gran-colombia/", now), ("/la-gran-colombia/proyecto/", now), ("/ayudas-y-convocatorias/", now), ("/el-tiempo/", now), ("/bolsa/", now), ("/boletin/", now), ("/correcciones/", now)] + [(f"/{slug}/", now) for slug in secciones_co]
    urls += [(u, now) for u in extra_urls]
    urls += [(f"/tema/{t}/", max(a["updated"] for a in arts)) for t, arts in by_tema.items()]
    urls += [(a["url"], a["updated"]) for a in articles] + [(p["url"], None) for p in pages]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        lm = f"<lastmod>{iso(d)}</lastmod>" if d else ""
        sm.append(f"<url><loc>{xesc(BASE + u)}</loc>{lm}</url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))

    news = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">']
    cutoff = now - timedelta(hours=48)
    recent = [a for a in articles if a["date"] >= cutoff] or articles[:10]
    for a in recent[:1000]:
        news.append("<url><loc>%s</loc><news:news><news:publication><news:name>%s</news:name><news:language>es</news:language></news:publication>"
                    "<news:publication_date>%s</news:publication_date><news:title>%s</news:title></news:news></url>"
                    % (xesc(a["abs_url"]), xesc(cfg["site_name"]), iso(a["date"]), xesc(a["title"])))
    news.append("</urlset>")
    open(os.path.join(OUT, "news-sitemap.xml"), "w", encoding="utf-8").write("\n".join(news))

    rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           f"<title>{xesc(cfg['site_name'])}</title><link>{BASE}/</link><description>{xesc(DESC_SITIO)}</description><language>es-co</language>",
           f'<atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>']
    for a in articles[:50]:
        rss.append(f"<item><title>{xesc(a['title'])}</title><link>{xesc(a['abs_url'])}</link><guid>{xesc(a['abs_url'])}</guid>"
                   f"<pubDate>{a['date'].strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate><description>{xesc(a.get('dek',''))}</description></item>")
    rss.append("</channel></rss>")
    open(os.path.join(OUT, "feed.xml"), "w", encoding="utf-8").write("\n".join(rss))

    # Versión de la edición: el modo aplicación la consulta para recargarse solo cuando hay algo nuevo
    json.dump({"build": now.strftime("%Y%m%d%H%M"), "ed": ed_id}, open(os.path.join(OUT, "version.json"), "w"))
    open(os.path.join(OUT, "robots.txt"), "w").write(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n")
    open(os.path.join(OUT, "CNAME"), "w").write(BASE.replace("https://", "") + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    # Ninguna foto se repite entre noticias (queja del dueño, 10 dic. 2026): si pasa, se avisa aquí.
    rep = ""
    try:
        _ph = json.load(open(os.path.join(ROOT, "data", "photos.json"), encoding="utf-8")).get("photos", {})
        _cnt = {}
        for _slug, _v in _ph.items():
            _cnt.setdefault(_v.get("commons"), []).append(_slug)
        _dup = {c: ss for c, ss in _cnt.items() if c and len(ss) > 1}
        if _dup:
            rep = " · AVISO, FOTOS REPETIDAS: " + "; ".join(f"{c} ({', '.join(ss)})" for c, ss in _dup.items())
    except Exception as e:
        rep = f" · AVISO: no se pudo revisar si hay fotos repetidas ({e})"
    print(f"Listo: {len(articles)} artículos, {len(pages)} páginas.{rep}")


if __name__ == "__main__":
    main()
