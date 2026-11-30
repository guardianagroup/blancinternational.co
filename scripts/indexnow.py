"""Avisa a los buscadores que usan IndexNow (Bing, Yandex, Seznam, Naver…) de las páginas nuevas o
actualizadas, para que las indexen en minutos y no en días. Google no usa IndexNow: lee sitemap.xml
y news-sitemap.xml. Se ejecuta en GitHub Actions después de publicar, solo cuando hay cambios en main.
"""
import glob
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://blancinternational.co"


def main():
    keys = [os.path.basename(f)[:-4] for f in glob.glob(os.path.join(ROOT, "root", "*.txt"))
            if re.fullmatch(r"[0-9a-f]{32}", os.path.basename(f)[:-4])]
    if not keys:
        print("No hay clave de IndexNow en root/")
        return
    key = keys[0]
    cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    cutoff = datetime.now(timezone(timedelta(hours=-5))) - timedelta(hours=48)
    urls = [BASE + "/", BASE + "/colombia/", BASE + "/ultima-hora/"] + [f"{BASE}/{s['slug']}/" for s in cfg["sections"] if s["slug"] != "colombia"]
    for path in glob.glob(os.path.join(ROOT, "content", "articles", "*.md")):
        m = re.match(r"^---\n(.*?)\n---\n", open(path, encoding="utf-8").read(), re.S)
        fm = yaml.safe_load(m.group(1)) if m else {}
        d = fm.get("updated") or fm.get("date")
        if isinstance(d, str):
            d = datetime.fromisoformat(d)
        if d and d.tzinfo and d >= cutoff:
            slug = fm.get("slug") or os.path.splitext(os.path.basename(path))[0]
            urls.append(f"{BASE}/{fm.get('section', 'colombia')}/{slug}/")
            for t in fm.get("temas") or []:
                urls.append(f"{BASE}/tema/{t}/")
    urls = sorted(set(urls))
    body = json.dumps({"host": "blancinternational.co", "key": key, "keyLocation": f"{BASE}/{key}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print("IndexNow:", r.status, "·", len(urls), "direcciones")
    except Exception as e:
        print("IndexNow no respondió bien:", e, file=sys.stderr)


if __name__ == "__main__":
    main()
