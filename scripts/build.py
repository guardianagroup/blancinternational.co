#!/usr/bin/env python3
"""Genera el diario Blanc International como sitio estático en _site/."""
import json
import os
import re
import shutil
import sys
import glob
import html
from datetime import datetime, timezone, timedelta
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


MD = markdown.Markdown(extensions=["extra", "sane_lists", "smarty"], extension_configs={"smarty": {"substitutions": {"left-double-quote": "«", "right-double-quote": "»"}}})


def render_md(text):
    MD.reset()
    h = MD.convert(text or "")
    # Bloques especiales: > [!dato] ... -> caja destacada
    h = re.sub(r"<blockquote>\s*<p>\[!(dato|clave|pregunta|respuesta)\]\s*", lambda m: f'<blockquote class="box box-{m.group(1)}"><p>', h)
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
        a["og"] = f"/og/{a['slug']}.png"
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


def make_og(a, fonts_dir, out_path, generic=False):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return False
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), (19, 28, 40))
    d = ImageDraw.Draw(img)
    serif_b = os.path.join(fonts_dir, "DejaVuSerif-Bold.ttf")
    serif = os.path.join(fonts_dir, "Lora-Variable.ttf")

    def font(p, size, bold=False):
        try:
            f = ImageFont.truetype(p, size)
            if bold and "Variable" in p:
                try:
                    f.set_variation_by_name("Bold")
                except Exception:
                    pass
            return f
        except Exception:
            return ImageFont.load_default()

    accent = (214, 84, 56)
    d.rectangle([0, 0, W, 10], fill=accent)
    d.text((60, 44), "BLANC", font=font(serif_b, 46), fill=(255, 255, 255))
    d.text((60, 100), "INTERNATIONAL", font=font(serif_b, 15), fill=(160, 172, 188))
    cover = a.get("cover") or {}
    kicker = (a.get("kicker") or SECTIONS.get(a.get("section", ""), {}).get("name", "")).upper()
    d.text((60, 160), kicker, font=font(serif_b, 22), fill=accent)
    y = 200
    if cover.get("number") and not generic:
        d.text((60, y), str(cover["number"]), font=font(serif_b, 120), fill=(255, 255, 255))
        y += 140
        if cover.get("unit"):
            d.text((64, y), cover["unit"], font=font(serif, 30, True), fill=(220, 226, 234))
            y += 52
    title = a.get("title", "")
    f = font(serif, 44 if len(title) < 80 else 38, True)
    words, lines, cur = title.split(), [], ""
    maxw = W - 120
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    max_lines = 3 if y > 300 else 4
    lines = lines[:max_lines]
    y = max(y + 6, H - 60 - len(lines) * 54)
    for ln in lines:
        d.text((60, y), ln, font=f, fill=(255, 255, 255))
        y += 54
    d.text((W - 330, 52), "blancinternational.co", font=font(serif, 22), fill=(160, 172, 188))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    return True


def main():
    now = datetime.now(BOG)
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), os.path.join(OUT, "static"))
    for f in glob.glob(os.path.join(ROOT, "root", "*")):
        shutil.copy(f, OUT)

    articles = load_articles()
    pages = load_pages()
    live = load_json("live.json", {"items": [], "updated": None})
    markets = load_json("markets.json", {})
    comments = load_json("comments.json", {"by_slug": {}}).get("by_slug", {})
    casos = load_json("casos.json", {"casos": []})
    latam = load_json("latam_gdp.json", {})
    sabias = load_json("sabias.json", {"items": []})

    items = live.get("items", [])
    for it in items:
        it["hora"] = hora(it["date"])
    live_by = {}
    for it in items:
        live_by.setdefault(it["section"], []).append(it)
        if it.get("country") == "co" and it["section"] != "colombia":
            live_by.setdefault("colombia", []).append(it)
    live_co = [i for i in items if i.get("country") == "co" or i["section"] == "colombia"]

    env = Environment(loader=FileSystemLoader(os.path.join(ROOT, "templates")), autoescape=select_autoescape(["html", "xml"]))
    env.filters.update(fecha_larga=fecha_larga, fecha_corta=fecha_corta, hora=hora, iso=iso, miles=miles,
                       tojson_safe=lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/"))
    public_cfg = {"base": BASE, "supabase": cfg.get("supabase", {}), "site": cfg["site_name"]}
    common = dict(cfg=cfg, sections=cfg["sections"], base=BASE, now=now, today=fecha_larga(now),
                  markets=markets, public_cfg=public_cfg, live_updated=live.get("updated"),
                  build_id=now.strftime("%Y%m%d%H%M"))

    def by_section(slug):
        return [a for a in articles if slug in a["sections_all"]]

    def write(url, tpl, **ctx):
        path = os.path.join(OUT, url.strip("/"), "index.html") if url.endswith("/") else os.path.join(OUT, url.strip("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        page_ctx = dict(common)
        page_ctx.update(ctx)
        page_ctx.setdefault("canonical", BASE + url)
        page_ctx.setdefault("path", url)
        html_out = env.get_template(tpl).render(**page_ctx)
        open(path, "w", encoding="utf-8").write(html_out)

    featured = [a for a in articles if a.get("featured")] or articles[:1]
    hero = featured[0] if featured else None
    rest = [a for a in articles if a is not hero]
    colombia_arts = by_section("colombia")

    write("/", "home.html", hero=hero, articles=rest, colombia=colombia_arts, live=items[:14],
          live_by=live_by, by_section=by_section, casos=casos, sabias=sabias,
          title=f"{cfg['site_name']} · Noticias de Colombia y del mundo, minuto a minuto",
          description=cfg["description"])

    write("/colombia/", "colombia.html", articles=colombia_arts, live=live_co[:40], casos=casos, sabias=sabias,
          title="Colombia · Política, corrupción, economía y deporte · Blanc International",
          description=SECTIONS["colombia"]["desc"], section=SECTIONS["colombia"])

    for s in cfg["sections"]:
        if s["slug"] == "colombia":
            continue
        write(f"/{s['slug']}/", "section.html", section=s, articles=by_section(s["slug"]),
              live=live_by.get(s["slug"], [])[:60],
              title=f"{s['name']} · Blanc International", description=s["desc"])

    write("/ultima-hora/", "live.html", live=items, title="Minuto a minuto · Última hora · Blanc International",
          description="Cronología de titulares de Colombia y el mundo, actualizada automáticamente cada pocos minutos.")

    for a in articles:
        related = [b for b in articles if b is not a and set(b["sections_all"]) & set(a["sections_all"])][:4]
        tpl = a.get("template", "article.html")
        write(a["url"], tpl, a=a, related=related, comments=comments.get(a["slug"], []),
              casos=casos, latam=latam, sabias=sabias, live=live_co[:12],
              title=f"{a.get('seo_title') or a['title']} · Blanc International", description=a["description"],
              og_image=BASE + a["og"], og_type="article")

    for p in pages:
        write(p["url"], "page.html", p=p, title=f"{p['title']} · Blanc International", description=p.get("description", ""),
              comments=comments.get(p["slug"], []))

    write("/buscar/", "search.html", title="Buscar · Blanc International", description="Busca en Blanc International.")
    write("/404.html", "404.html", title="Página no encontrada · Blanc International", description="", canonical=BASE + "/")

    # Datos para el navegador
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    json.dump(live, open(os.path.join(OUT, "data", "live.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(markets, open(os.path.join(OUT, "data", "markets.json"), "w", encoding="utf-8"), ensure_ascii=False)
    idx = [{"t": a["title"], "d": a.get("dek", ""), "u": a["url"], "s": SECTIONS.get(a["section"], {}).get("name", ""), "f": fecha_corta(a["date"])} for a in articles]
    json.dump(idx, open(os.path.join(OUT, "data", "search.json"), "w", encoding="utf-8"), ensure_ascii=False)

    # Imágenes para compartir
    fonts_dir = os.path.join(ROOT, "static", "fonts")
    for a in articles:
        make_og(a, fonts_dir, os.path.join(OUT, a["og"].strip("/")))
    make_og({"title": cfg["tagline"], "kicker": "Diario internacional hecho en Colombia"}, fonts_dir, os.path.join(OUT, "og", "blanc.png"), generic=True)

    # Sitemaps
    urls = [("/", now), ("/colombia/", now), ("/ultima-hora/", now)] + [(f"/{s['slug']}/", now) for s in cfg["sections"] if s["slug"] != "colombia"]
    urls += [(a["url"], a["updated"]) for a in articles] + [(p["url"], now) for p in pages]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        sm.append(f"<url><loc>{xesc(BASE + u)}</loc><lastmod>{iso(d)}</lastmod></url>")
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
           f"<title>{xesc(cfg['site_name'])}</title><link>{BASE}/</link><description>{xesc(cfg['description'])}</description><language>es-co</language>",
           f'<atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>']
    for a in articles[:50]:
        rss.append(f"<item><title>{xesc(a['title'])}</title><link>{xesc(a['abs_url'])}</link><guid>{xesc(a['abs_url'])}</guid>"
                   f"<pubDate>{a['date'].strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate><description>{xesc(a.get('dek',''))}</description></item>")
    rss.append("</channel></rss>")
    open(os.path.join(OUT, "feed.xml"), "w", encoding="utf-8").write("\n".join(rss))

    open(os.path.join(OUT, "robots.txt"), "w").write(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n")
    open(os.path.join(OUT, "CNAME"), "w").write(BASE.replace("https://", "") + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print(f"Listo: {len(articles)} artículos, {len(pages)} páginas, {len(items)} titulares en vivo.")


if __name__ == "__main__":
    main()
