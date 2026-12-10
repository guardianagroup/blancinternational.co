/* Blanc International · service worker: abre rápido y funciona sin conexión */
const V = "blanc-v7";
const SHELL = ["/", "/static/style.css", "/static/app.js", "/static/icon-192.png", "/static/favicon.svg", "/ultima-hora/"];
self.addEventListener("install", e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (url.pathname === "/version.json") return;
  if (url.pathname.startsWith("/static/video/")) return;   // los vídeos los sirve el navegador (piden trozos)
  if ((url.pathname.startsWith("/static/") && url.pathname !== "/static/app.js") || url.pathname.startsWith("/og/")) {
    e.respondWith(caches.match(req).then(r => r || fetch(req).then(res => { const c = res.clone(); caches.open(V).then(x => x.put(req, c)); return res; })));
    return;
  }
  // Noticias y datos: siempre lo más nuevo; si no hay red, la copia guardada.
  // Las páginas se piden «sin caché»: el servidor guarda copias 10 minutos y así la portada nunca llega vieja.
  const net = req.mode === "navigate"
    ? fetch(req.url, { cache: "no-cache", credentials: "same-origin" }).then(r => r.redirected ? fetch(req) : r)
    : fetch(req);
  e.respondWith(net.then(res => { if (res.ok && req.mode === "navigate") { const c = res.clone(); caches.open(V).then(x => x.put(req, c)); } return res; })
    .catch(() => caches.match(req).then(r => r || caches.match("/"))));
});
