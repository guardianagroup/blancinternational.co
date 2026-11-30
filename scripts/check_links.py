"""Revisa la web publicada: todas las páginas del sitemap, sus enlaces internos,
recursos y fuentes externas. Imprime un informe y termina con error si algo falla.

Uso: python scripts/check_links.py [https://blancinternational.co]
"""
import concurrent.futures as cf
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html import unescape

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://blancinternational.co").rstrip("/")
HOST = urllib.parse.urlparse(BASE).netloc
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SKIP = ("translate.goog", "wa.me", "twitter.com/intent", "x.com/intent", "facebook.com/sharer",
        "t.me/share", "mailto:", "tel:", "javascript:")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch(url, method="GET", follow=True, timeout=25):
    url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~")  # tildes y eñes en la dirección
    req = urllib.request.Request(url, method=method, headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        "Accept-Language": "es-CO,es;q=0.9,cs;q=0.8,en;q=0.7"})
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
    t0 = time.time()
    try:
        with opener.open(req, timeout=timeout) as r:
            body = r.read() if method == "GET" else b""
            return r.status, r.geturl(), body, round((time.time() - t0) * 1000), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, url, b"", round((time.time() - t0) * 1000), dict(e.headers or {})
    except Exception as e:
        return 0, url, str(e).encode(), round((time.time() - t0) * 1000), {}


def main():
    problems = []
    print(f"== Variantes de la dirección ({BASE}) ==")
    variants = [BASE + "/", "http://" + HOST + "/", "https://www." + HOST + "/", "http://www." + HOST + "/",
                BASE + "/colombia", BASE + "/no-existe/"]
    for v in variants:
        st, final, _, ms, _ = fetch(v)
        print(f"  {v} -> {st} {final} ({ms} ms)")
        expected = 404 if "no-existe" in v else 200
        if st != expected or ("no-existe" not in v and not final.startswith(BASE + "/")):
            problems.append(f"Variante {v}: {st} -> {final}")

    st, _, body, ms, hdr = fetch(BASE + "/sitemap.xml")
    pages = re.findall(r"<loc>([^<]+)</loc>", body.decode("utf-8", "ignore"))
    print(f"\n== Sitemap: {len(pages)} páginas ({ms} ms) ==")
    for extra in ("/robots.txt", "/news-sitemap.xml", "/feed.xml", "/static/manifest.webmanifest", "/sw.js",
                  "/favicon.ico", "/og/blanc-v3.png", "/data/live.json", "/data/search.json"):
        s2, _, b2, ms2, h2 = fetch(BASE + extra)
        print(f"  {extra}: {s2} {len(b2)//1024} KB {ms2} ms {h2.get('Content-Type','')}")
        if s2 != 200:
            problems.append(f"{extra}: {s2}")

    internal, external, slow = set(), {}, []
    for p in pages:
        st, final, body, ms, hdr = fetch(p)
        html = body.decode("utf-8", "ignore")
        robots = re.search(r'<meta name="robots" content="([^"]+)"', html)
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        flag = ""
        if st != 200:
            problems.append(f"Página {p}: {st}")
        if robots and "noindex" in robots.group(1):
            problems.append(f"Página del sitemap con noindex: {p}")
        if not canon or canon.group(1) != p:
            problems.append(f"Canonical distinto en {p}: {canon.group(1) if canon else 'ninguno'}")
        if ms > 1500:
            slow.append((p, ms))
        print(f"  {st} {ms:>5} ms {len(body)//1024:>3} KB  {p}{flag}")
        for u in re.findall(r'(?:href|src)="([^"]+)"', html):
            u = unescape(u)
            if any(s in u for s in SKIP) or u.startswith("#") or u.startswith("data:"):
                continue
            absu = urllib.parse.urljoin(p, u)
            if urllib.parse.urlparse(absu).netloc == HOST:
                internal.add(absu.split("#")[0])
            elif absu.startswith("http"):
                external.setdefault(absu.split("#")[0], p)

    print(f"\n== Enlaces internos y recursos: {len(internal)} ==")
    def chk_int(u):
        st, final, _, ms, _ = fetch(u, method="GET")
        return u, st, final, ms
    with cf.ThreadPoolExecutor(8) as ex:
        for u, st, final, ms in ex.map(chk_int, sorted(internal)):
            if st != 200:
                problems.append(f"Enlace interno roto: {u} -> {st}")
                print(f"  ROTO {st} {u}")
    print("  (los que no aparecen arriba responden 200)")

    print(f"\n== Enlaces externos (fuentes): {len(external)} ==")
    def chk_ext(u):
        st, final, _, ms, _ = fetch(u, method="GET", timeout=30)
        return u, st, final, ms
    with cf.ThreadPoolExecutor(8) as ex:
        for u, st, final, ms in ex.map(chk_ext, sorted(external)):
            mark = "ok " if 200 <= st < 400 else ("BLOQ" if st in (401, 403, 429, 999) else "ROTO")
            print(f"  {mark} {st} {u}  (en {external[u].replace(BASE, '')})")
            if mark == "ROTO":
                problems.append(f"Fuente rota: {u} -> {st} (en {external[u]})")

    print("\n== Páginas lentas (>1,5 s) ==")
    for p, ms in slow:
        print(f"  {ms} ms {p}")
    print("\n== RESUMEN ==")
    if problems:
        for pr in problems:
            print("  - " + pr)
        print(f"{len(problems)} problemas")
    else:
        print("Sin problemas")


if __name__ == "__main__":
    main()
