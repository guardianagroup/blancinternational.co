#!/usr/bin/env python3
"""Lee las fuentes RSS, las divisas y los comentarios, y deja todo en data/.

Se ejecuta en GitHub Actions cada pocos minutos. Si una fuente falla, se salta
y el resto sigue. Solo se guarda titular, medio, hora y enlace (nunca el texto
de la noticia ajena).
"""
import json
from concurrent.futures import ThreadPoolExecutor
import os
import re
import unicodedata
import sys
import time
import hashlib
import html
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
UA = "Mozilla/5.0 (compatible; BlancInternationalBot/1.0; +https://blancinternational.co)"
MAX_ITEMS = 900
MAX_AGE_H = 72
PER_SECTION = 90          # cupo por sección: que ninguna se quede vacía
SLOW_AGE_H = {"curiosidades": 240, "cultura": 168, "ciencia": 168, "tecnologia": 120}

SECTION_KEYWORDS = {
    "deportes": ["fútbol", "futbol", "gol", "liga", "selección", "seleccion", "copa", "partido", "tenis", "ciclismo", "nba", "f1", "fórmula 1", "betplay", "mundial"],
    "economia": ["dólar", "dolar", "bolsa", "inflación", "inflacion", "banco", "petróleo", "petroleo", "acciones", "economía", "economia", "empleo", "tasa", "fmi", "pib"],
    "tecnologia": ["inteligencia artificial", " ia ", "openai", "google", "apple", "microsoft", "chip", "ciberataque", "app", "software", "robot"],
    "ciencia": ["científicos", "cientificos", "nasa", "estudio", "descubren", "espacio", "salud", "vacuna", "planeta", "telescopio"],
    "politica": ["presidente", "congreso", "senado", "gobierno", "ministro", "elecciones", "partido", "ley", "corte"],
}


def log(*a):
    print(*a, file=sys.stderr)


def get(url, timeout=20):
    # Las direcciones con tildes (insólito, récord…) fallaban en silencio: se codifican
    url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def text(el):
    if el is None:
        return ""
    return "".join(el.itertext()).strip()


def strip_ns(tag):
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = parsedate_to_datetime(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc)
    except Exception:
        pass
    try:
        s2 = s.replace("Z", "+00:00")
        d = datetime.fromisoformat(s2)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc)
    except Exception:
        return None


# Emojis y símbolos decorativos (🔴, 🔭, ▶…) y etiquetas sueltas al principio (#Noti90).
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D\u20E3]+")
REDES = {"facebook", "instagram", "tiktok", "youtube", "twitter", "x", "threads", "linkedin", "whatsapp", "telegram"}
REDES_DOM = ("facebook.com", "instagram.com", "tiktok.com", "youtube.com", "twitter.com", "x.com", "threads.net", "linkedin.com", "t.me", "whatsapp.com")


def es_red_social(source, url=""):
    if (source or "").strip().lower() in REDES:
        return True
    dom = urllib.parse.urlparse(url or "").netloc.lower().removeprefix("www.").removeprefix("m.")
    return any(dom == d or dom.endswith("." + d) for d in REDES_DOM)


def clean_title(t):
    t = html.unescape(re.sub(r"<[^>]+>", "", t or "")).strip()
    t = EMOJI.sub(" ", t)
    t = re.sub(r"([/|_*=#~-])\1{2,}", " ", t)      # //////, ||||, ____…
    t = re.sub(r"^(?:#\w+\s+)+", "", t.strip())   # #Noti90 al principio
    t = re.sub(r"\s+", " ", t)
    return t.strip(" -–—|:·")


def parse_feed(raw, feed):
    items = []
    root = ET.fromstring(raw)
    nodes = [n for n in root.iter() if strip_ns(n.tag) in ("item", "entry")]
    for n in nodes:
        title = link = date = src = srcurl = ""
        for c in n:
            tag = strip_ns(c.tag)
            if tag == "title":
                title = text(c)
            elif tag == "link":
                link = c.get("href") or text(c) or link
            elif tag in ("pubDate", "published", "updated", "date") and not date:
                date = text(c)
            elif tag == "source":
                src = text(c)
                srcurl = c.get("url") or ""
        title = clean_title(title)
        if not title or not link:
            continue
        if es_red_social(src, srcurl):
            continue  # el minuto a minuto es de medios, no de publicaciones de redes sociales
        source = feed["source"]
        # Google Noticias: "Titular - Medio"
        if "news.google.com" in feed["url"]:
            if src:
                source = src
                if title.endswith(" - " + src):
                    title = title[: -(len(src) + 3)]
            elif " - " in title:
                title, source = title.rsplit(" - ", 1)
        d = parse_date(date) or datetime.now(timezone.utc)
        items.append({
            "title": title.strip(),
            "link": link.strip(),
            "source": source.strip(),
            "date": d.isoformat(),
            "section": feed.get("section", "mundo"),
            "country": feed.get("country", "co" if feed.get("section") == "colombia" else "intl"),
            "tag": feed.get("tag", ""),
            "feed": feed["id"],
        })
    return items


def norm_key(title):
    t = title.lower()
    t = re.sub(r"[^a-z0-9áéíóúñü ]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return hashlib.sha1(t[:90].encode()).hexdigest()[:16]


# Titulares repetidos (pedido del dueño, 10 dic. 2026: «vigila que no se repitan noticias, veo una repetida en cultura»).
# La misma noticia llega de varias fuentes (o de Google Noticias) con el titular cortado, con una palabra de más
# o con el nombre del medio al final. Se considera repetida si un titular es el otro cortado, o si comparten
# casi todas sus palabras importantes. Se queda la primera; si esa venía cortada, se toma el titular completo.
_VACIAS = {"el", "la", "los", "las", "de", "del", "y", "en", "a", "que", "un", "una", "por", "con", "para", "al",
           "se", "su", "sus", "lo", "es", "o", "como", "mas", "tras", "sobre", "ya", "sin", "pero", "este", "esta"}


def _plano_titulo(t):
    t = unicodedata.normalize("NFD", t or "").encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _palabras(t):
    return {w for w in _plano_titulo(t).split() if w not in _VACIAS and len(w) > 2}


def quitar_medio_al_final(t, source):
    """«Titular | Señal Colombia» → «Titular», solo si lo de después de la raya es el nombre del medio."""
    m = re.match(r"^(.{25,}?)\s+[|\-–—]\s+([^|\-–—]{2,45})$", t or "")
    if not m:
        return t
    fin, med = _palabras(m.group(2)), _palabras(source or "")
    if fin and med and (fin <= med or med <= fin):
        return m.group(1).strip()
    return t


def es_repetido(a, b, wa=None, wb=None):
    pa, pb = _plano_titulo(a), _plano_titulo(b)
    if not pa or not pb:
        return False
    corto, largo = (pa, pb) if len(pa) <= len(pb) else (pb, pa)
    if len(corto) >= 25 and largo.startswith(corto[:max(25, len(corto) - 6)]):
        return True
    wa = wa if wa is not None else _palabras(a)
    wb = wb if wb is not None else _palabras(b)
    if len(wa) < 4 or len(wb) < 4:
        return False
    comun = len(wa & wb)
    return comun / min(len(wa), len(wb)) >= 0.8 and comun / max(len(wa), len(wb)) >= 0.6


def parece_cortado(corto, largo):
    """¿El titular «corto» es el «largo» cortado a mitad de palabra?"""
    pc, pl = _plano_titulo(corto), _plano_titulo(largo)
    if not pl.startswith(pc) or len(pl) <= len(pc):
        return False
    ultima = pc.split(" ")[-1] if pc else ""
    return ultima not in pl.split(" ")


GENERALES = {"gn-co", "espectador", "semana", "eltiempo", "elpais", "bbc", "dw", "f24",
             "cnn-es", "rfi-es", "euronews", "rtve-int", "europapress-int", "elmundo-int", "lavanguardia-int",
             "elpais-america", "elpais-int", "clarin-mundo", "abc-int", "caracol", "blu", "elcolombiano",
             "eluniversal", "elheraldo", "noticiascaracol", "infobae-co", "eltiempo-bogota", "verdadabierta"}


def refine_section(it):
    """Las fuentes generales se reparten por sección según palabras clave."""
    if it["feed"] in GENERALES:
        low = " " + it["title"].lower() + " "
        for sec, kws in SECTION_KEYWORDS.items():
            if any(k in low for k in kws):
                if sec in ("deportes", "economia", "tecnologia", "ciencia"):
                    it["section"] = sec
                    break
                if sec == "politica" and it["country"] == "co":
                    it["section"] = "politica"
                    break
    return it


def load_previous(base_url):
    path = os.path.join(DATA, "live.json")
    prev = []
    if os.path.exists(path):
        try:
            prev = json.load(open(path, encoding="utf-8")).get("items", [])
        except Exception:
            prev = []
    if not prev and base_url:
        try:
            prev = json.loads(get(base_url.rstrip("/") + "/data/live.json", 15)).get("items", [])
            log("Historial anterior recuperado:", len(prev))
        except Exception as e:
            log("Sin historial anterior:", e)
    return prev


def fetch_feeds(cfg):
    feeds = json.load(open(os.path.join(DATA, "feeds.json"), encoding="utf-8"))["feeds"]
    items = []
    ok = 0
    def una(f):
        try:
            return f, parse_feed(get(f["url"]), f), None
        except Exception as e:
            return f, None, e
    with ThreadPoolExecutor(max_workers=12) as ex:   # en paralelo: con muchas fuentes, una a una tardaba demasiado
        leidas = list(ex.map(una, feeds))
    for f, got, err in leidas:
        try:
            if err is not None:
                raise err
            if f["id"] == "usgs":
                for i in got:
                    i["title"] = "Sismo " + i["title"].replace(" of ", " de ")
            items.extend(refine_section(i) for i in got[:40])
            ok += 1
            log(f"OK  {f['id']}: {len(got)}")
        except Exception as e:
            log(f"ERR {f['id']}: {e}")
    prev = load_previous(cfg.get("base_url"))
    now = datetime.now(timezone.utc)
    seen = {}
    palabras_de, indice, repetidos = {}, {}, 0
    for it in items + prev:
        # También se limpian los guardados: fuera publicaciones de redes sociales y adornos del titular
        if es_red_social(it.get("source", "")):
            continue
        it["title"] = quitar_medio_al_final(clean_title(it.get("title", "")), it.get("source", ""))
        if not it["title"]:
            continue
        k = norm_key(it["title"])
        if k in seen:
            continue
        # ¿La misma noticia con otro titular (cortado, con una palabra de más…)? Solo se compara con los que
        # comparten al menos dos palabras importantes, para que sea rápido.
        w = _palabras(it["title"])
        cuenta = {}
        for x in w:
            for j in indice.get(x, ()):
                cuenta[j] = cuenta.get(j, 0) + 1
        gemelo = next((j for j, c in cuenta.items() if c >= 2 and es_repetido(it["title"], seen[j]["title"], w, palabras_de[j])), None)
        if gemelo:
            repetidos += 1
            if parece_cortado(seen[gemelo]["title"], it["title"]):
                seen[gemelo]["title"] = it["title"]
            continue
        d = parse_date(it["date"]) or now
        if d > now + timedelta(minutes=10):
            d = now
            it["date"] = d.isoformat()
        if now - d > timedelta(hours=SLOW_AGE_H.get(it.get("section"), MAX_AGE_H)):
            continue
        it["id"] = k
        seen[k] = it
        palabras_de[k] = w
        for x in w:
            indice.setdefault(x, []).append(k)
    log(f"Titulares repetidos quitados: {repetidos}")
    ordered = sorted(seen.values(), key=lambda x: x["date"], reverse=True)
    count, allitems = {}, []
    for it in ordered:
        sec = it.get("section", "mundo")
        if count.get(sec, 0) >= PER_SECTION:
            continue
        count[sec] = count.get(sec, 0) + 1
        allitems.append(it)
    allitems = allitems[:MAX_ITEMS]
    log("Por sección:", count)
    out = {"updated": now.isoformat(), "sources_ok": ok, "sources_total": len(feeds), "items": allitems}
    json.dump(out, open(os.path.join(DATA, "live.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    log(f"Titulares guardados: {len(allitems)} ({ok}/{len(feeds)} fuentes)")


def fetch_world(old, base_url=""):
    """Bolsas, materias primas y grandes empresas (data/bolsas.json). Como mucho cada 10 minutos:
    si lo publicado es más nuevo, se reutiliza. Precios con al menos 15 minutos de retraso."""
    now = datetime.now(timezone.utc)
    try:
        conf = json.load(open(os.path.join(DATA, "bolsas.json"), encoding="utf-8"))
    except Exception as e:
        log("ERR bolsas (configuración):", e)
        return old
    if not (old and old.get("updated")) and base_url:
        try:
            old = json.loads(get(base_url.rstrip("/") + "/data/markets.json", 15)).get("world") or old
        except Exception:
            pass
    if old and old.get("updated"):
        try:
            if now - datetime.fromisoformat(old["updated"]) < timedelta(minutes=10):
                return old
        except Exception:
            pass
    syms = ",".join(i["sym"] for i in conf.get("items", []))
    q = {}
    for host in ("query1", "query2"):
        try:
            raw = get(f"https://{host}.finance.yahoo.com/v8/finance/spark?symbols={syms}&range=1d&interval=1d", 15)
            j = json.loads(raw)
            for sym, v in (j or {}).items():
                closes = [c for c in (v.get("close") or []) if c is not None]
                prev = v.get("chartPreviousClose") or v.get("previousClose")
                if closes and prev:
                    last = closes[-1]
                    ts = (v.get("timestamp") or [None])[-1]
                    q[sym] = {"p": round(last, 4), "prev": round(prev, 4), "ch": round((last - prev) / prev * 100, 2), "t": ts}
            if q:
                break
        except Exception as e:
            log(f"ERR bolsas ({host}):", e)
    if not q:
        return old
    log(f"Bolsas: {len(q)} de {len(conf.get('items', []))}")
    return {"updated": now.isoformat(), "source": conf.get("datos", ""), "q": q}


def fetch_markets(base_url=""):
    out = {"updated": datetime.now(timezone.utc).isoformat()}
    try:
        raw = get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml")
        root = ET.fromstring(raw)
        rates = {}
        day = ""
        for c in root.iter():
            if strip_ns(c.tag) == "Cube":
                if c.get("time"):
                    day = c.get("time")
                if c.get("currency"):
                    rates[c.get("currency")] = float(c.get("rate"))
        out["ecb"] = {"date": day, "rates": {k: rates[k] for k in ("USD", "GBP", "BRL", "MXN", "JPY", "CHF", "CNY") if k in rates}}
    except Exception as e:
        log("ERR BCE:", e)
    try:
        q = urllib.parse.quote("vigenciadesde DESC")
        raw = get(f"https://www.datos.gov.co/resource/32sa-8pi3.json?$order={q}&$limit=2")
        rows = json.loads(raw)
        if rows:
            out["trm"] = {"value": float(rows[0]["valor"]), "since": rows[0].get("vigenciadesde", "")[:10],
                          "prev": float(rows[1]["valor"]) if len(rows) > 1 else None}
    except Exception as e:
        log("ERR TRM:", e)
    old = {}
    p = os.path.join(DATA, "markets.json")
    if os.path.exists(p):
        try:
            old = json.load(open(p, encoding="utf-8"))
        except Exception:
            old = {}
    for k in ("ecb", "trm"):
        if k not in out and k in old:
            out[k] = old[k]
    try:
        w = fetch_world(old.get("world"), base_url)
        if w:
            out["world"] = w
    except Exception as e:
        log("ERR bolsas:", e)
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def fetch_comments(cfg):
    sb = cfg.get("supabase") or {}
    url, key = sb.get("url"), sb.get("anon_key")
    if not url or not key:
        log("Comentarios: Supabase sin configurar")
        return
    try:
        q = f"{url.rstrip('/')}/rest/v1/comments?select=id,slug,parent_id,name,body,created_at&approved=eq.true&order=created_at.asc&limit=5000"
        hdr = {"apikey": key, "User-Agent": UA}
        if key.startswith("eyJ"):
            hdr["Authorization"] = f"Bearer {key}"
        req = urllib.request.Request(q, headers=hdr)
        rows = json.loads(urllib.request.urlopen(req, timeout=20).read())
        by = {}
        for r in rows:
            by.setdefault(r["slug"], []).append(r)
        json.dump({"updated": datetime.now(timezone.utc).isoformat(), "by_slug": by},
                  open(os.path.join(DATA, "comments.json"), "w", encoding="utf-8"), ensure_ascii=False)
        log("Comentarios:", len(rows))
    except Exception as e:
        log("ERR comentarios:", e)


# ───────────── «Ayudas, convocatorias y leyes»: avisos de entidades públicas ─────────────
OFICIAL_MAX_DAYS = 45
OFICIAL_MAX = 500


def _plano(t):
    return unicodedata.normalize("NFD", t or "").encode("ascii", "ignore").decode().lower()


# Solo entra lo que sirve al lector: ayudas, convocatorias, empleo público y normas.
# El tipo sale de las palabras del titular (no de la búsqueda que lo trajo). Lo demás se descarta.
OF_CATS = [
    ("empleo", re.compile(r"\bempleos?\b|\bvacantes?\b|concurso de meritos|\bcnsc\b|ofertas? labora|feria (de|del) empleo|hoja de vida|carrera administrativa|convocatoria laboral")),
    ("ayudas", re.compile(r"subsidi|\bayudas?\b|apoyos? (economic|financier)|\bbonos?\b|transferencias? (monetaria|economica)|renta ciudadana|renta joven|colombia mayor|devolucion del iva|compensacion del iva|beneficiari|damnificad|mejoramiento de vivienda|\bviviendas?\b|arriendo|\balivios?\b|auxilio|\bsisben\b|adultos? mayor|incentivo|kits? (escolar|alimentari)|alimentacion escolar")),
    ("convocatorias", re.compile(r"convocatori|\bbecas?\b|\bcursos?\b|formacion|inscripci|estimulos?|\bconcursos?\b|credito educativo|\bicetex\b|matricula|\bcupos\b|diplomado|capacitaci|estudi(ar|os) (en el|al) exterior|\bsena\b.*\b(curso|cursos|formacion|inscri|oferta|programas?|tecnic|tecnolog|virtual|gratis)")),
    ("leyes", re.compile(r"\bley(es)?\b|decreto|resolucion|proyecto de ley|sancion(o|a|ada)\b|\breforma\b|plenaria|\baprob(o|ada|ado|aron)\b|acto legislativo|\bcircular\b|ordenanza|reglament|normativ|\bnorma\b")),
]


def limpiar_titulo_oficial(t):
    t = (t or "").strip()
    if " | " in t:
        a, b = t.rsplit(" | ", 1)
        if len(b) <= 40 and len(a) >= 20:
            t = a.strip()
    return t


def clasificar(title):
    t = _plano(title)
    if len(t) < 28 or len(t.split()) < 5:
        return None
    for cat, rx in OF_CATS:
        if rx.search(t):
            return cat
    return None


def es_oficial(domain):
    d = (domain or "").lower()
    return d.endswith(".gov.co") or d == "gov.co" or d.endswith("sena.edu.co")


def parse_oficial(raw, feed):
    out = []
    root = ET.fromstring(raw)
    for n in [n for n in root.iter() if strip_ns(n.tag) in ("item", "entry")]:
        title = link = date = src = srcurl = ""
        for c in n:
            tag = strip_ns(c.tag)
            if tag == "title":
                title = text(c)
            elif tag == "link":
                link = c.get("href") or text(c) or link
            elif tag in ("pubDate", "published", "updated") and not date:
                date = text(c)
            elif tag == "source":
                src, srcurl = text(c), c.get("url") or ""
        title = clean_title(title)
        if src and title.endswith(" - " + src):
            title = title[: -(len(src) + 3)]
        domain = urllib.parse.urlparse(srcurl).netloc.lower().removeprefix("www.")
        title = limpiar_titulo_oficial(title)
        cat = clasificar(title)
        if not title or not link or not es_oficial(domain) or not cat:
            continue
        d = parse_date(date) or datetime.now(timezone.utc)
        out.append({"title": title.strip(), "link": link.strip(), "source": (src or domain).strip(), "domain": domain,
                    "date": d.isoformat(), "cat": cat, "region": feed.get("region", ""), "feed": feed["id"]})
    return out


def fetch_oficial(cfg):
    path = os.path.join(DATA, "oficial_feeds.json")
    if not os.path.exists(path):
        return
    feeds = json.load(open(path, encoding="utf-8"))["feeds"]
    items, ok = [], 0
    for f in feeds:
        try:
            got = parse_oficial(get(f["url"]), f)
            items.extend(got[:40])
            ok += 1
            log(f"OK  {f['id']}: {len(got)}")
        except Exception as e:
            log(f"ERR {f['id']}: {e}")
    prev = []
    p = os.path.join(DATA, "oficial.json")
    if os.path.exists(p):
        try:
            prev = json.load(open(p, encoding="utf-8")).get("items", [])
        except Exception:
            prev = []
    if not prev and cfg.get("base_url"):
        try:
            prev = json.loads(get(cfg["base_url"].rstrip("/") + "/data/oficial.json", 15)).get("items", [])
        except Exception as e:
            log("Sin historial oficial:", e)
    now = datetime.now(timezone.utc)
    seen = {}
    for it in items + prev:
        it["title"] = limpiar_titulo_oficial(it.get("title", ""))
        cat = clasificar(it["title"])
        if not cat:
            continue
        it["cat"] = cat
        k = norm_key(it["title"])
        if k in seen:
            # Si el mismo aviso viene de una región, se guarda la región
            if it.get("region") and not seen[k].get("region"):
                seen[k]["region"] = it["region"]
            continue
        d = parse_date(it["date"]) or now
        if d > now + timedelta(minutes=10):
            it["date"] = now.isoformat()
            d = now
        if now - d > timedelta(days=OFICIAL_MAX_DAYS):
            continue
        it["id"] = k
        seen[k] = it
    allitems = sorted(seen.values(), key=lambda x: x["date"], reverse=True)[:OFICIAL_MAX]
    json.dump({"updated": now.isoformat(), "sources_ok": ok, "sources_total": len(feeds), "items": allitems},
              open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    log(f"Avisos oficiales guardados: {len(allitems)} ({ok}/{len(feeds)} fuentes)")


def fetch_clima(base_url=""):
    """El tiempo en las ciudades de data/clima.json (pedido del dueño, 11 dic. 2026: «un diario siempre da el
    pronóstico del tiempo»). Datos de Open-Meteo (CC BY 4.0), una sola petición para todas las ciudades y como
    mucho una vez por hora: si lo publicado es más nuevo, se reutiliza. Nunca frena la publicación."""
    now = datetime.now(timezone.utc)
    conf = json.load(open(os.path.join(DATA, "clima.json"), encoding="utf-8")).get("ciudades", [])
    out_path = os.path.join(DATA, "clima_live.json")
    old = None
    if base_url:
        try:
            old = json.loads(get(base_url.rstrip("/") + "/data/clima.json", 15))
        except Exception:
            old = None
    if old and old.get("updated") and old.get("ciudades"):
        try:
            mismas = [c.get("slug") for c in old["ciudades"]] == [c["slug"] for c in conf]
            if mismas and now - datetime.fromisoformat(old["updated"]) < timedelta(minutes=60):
                json.dump(old, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
                log("El tiempo: se reutiliza lo publicado (menos de una hora)")
                return
        except Exception:
            pass
    try:
        url = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(str(c["lat"]) for c in conf)
               + "&longitude=" + ",".join(str(c["lon"]) for c in conf)
               + "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
               + "&timezone=America%2FBogota&forecast_days=5")
        raw = json.loads(get(url, 25))
        if isinstance(raw, dict):      # con una sola ciudad la respuesta no es una lista
            raw = [raw]
        ciudades = []
        for c, r in zip(conf, raw):
            d = r.get("daily") or {}
            dias = []
            for i, f in enumerate(d.get("time") or []):
                def v(k):
                    a = d.get(k) or []
                    return a[i] if i < len(a) else None
                if v("temperature_2m_max") is None or v("temperature_2m_min") is None:
                    continue
                dias.append({"fecha": f, "max": round(v("temperature_2m_max")), "min": round(v("temperature_2m_min")),
                             "lluvia": v("precipitation_probability_max"), "codigo": v("weather_code")})
            if dias:
                ciudades.append({"slug": c["slug"], "nombre": c["nombre"], "portada": bool(c.get("portada")), "dias": dias})
        if len(ciudades) < max(1, len(conf) // 2):
            raise ValueError(f"solo {len(ciudades)} ciudades con datos")
        json.dump({"updated": now.isoformat(), "fuente": "Open-Meteo", "ciudades": ciudades},
                  open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
        log(f"El tiempo guardado: {len(ciudades)} ciudades")
    except Exception as e:
        log("ERR el tiempo:", e)
        if old and old.get("ciudades"):   # mejor el pronóstico de hace unas horas que nada (build.py lo esconde si pasa de 36 horas)
            json.dump(old, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    # Sin noticias de otros medios (dueño, 11 dic. 2026): ya no se leen titulares de agencias ni de diarios.
    # Se deja un live.json vacío para que nada viejo vuelva a salir.
    json.dump({"updated": datetime.now(timezone.utc).isoformat(), "items": []},
              open(os.path.join(DATA, "live.json"), "w", encoding="utf-8"))
    try:  # los avisos oficiales nunca deben frenar la publicación del diario
        fetch_oficial(cfg)
    except Exception as e:
        log("ERR avisos oficiales:", e)
    fetch_markets(cfg.get("base_url", ""))
    try:  # el tiempo nunca debe frenar la publicación del diario
        fetch_clima(cfg.get("base_url", ""))
    except Exception as e:
        log("ERR el tiempo:", e)
    fetch_comments(cfg)
