/* Blanc International · interacción del diario */
function boot() {
  "use strict";
  var B = window.BLANC || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var fmtCOP = function (n) { return "$" + Math.round(n).toLocaleString("es-CO"); };
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function hhmm(iso) { var d = new Date(iso); return d.toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "America/Bogota" }); }

  /* ---------- Minuto a minuto en vivo ---------- */
  var liveLists = $$("[data-live]");
  var lastIds = {};
  /* Dos ediciones: «co» = medios y temas de Colombia; «int» = el resto. «co:economia» o «int:economia» filtran además por sección */
  function isCo(i) { return i.country === "co" || i.section === "colombia"; }
  function filterItems(items, key) {
    if (key === "all") return items;
    if (key === "co") return items.filter(isCo);
    if (key === "int") return items.filter(function (i) { return !isCo(i); });
    var m = /^(co|int):(.+)$/.exec(key);
    if (m) return items.filter(function (i) { return i.section === m[2] && (m[1] === "co" ? isCo(i) : !isCo(i)); });
    return items.filter(function (i) { return i.section === key; });
  }
  function renderLive(items) {
    liveLists.forEach(function (ul) {
      var key = ul.getAttribute("data-live");
      if (/-b$/.test(key)) return;
      var n = parseInt(ul.getAttribute("data-n") || "10", 10);
      // «data-skip»: esta lista continúa a otra de la misma página (no repite sus primeros titulares)
      var skip = parseInt(ul.getAttribute("data-skip") || "0", 10);
      var list = filterItems(items, key).slice(skip, skip + n);
      if (skip) key += "+" + skip;
      if (!list.length) {
        var emp = ul.querySelector(".empty-live");
        if (emp) emp.innerHTML = 'Todavía no hay titulares nuevos aquí. <a href="/ultima-hora/">Ver todo el minuto a minuto →</a>';
        return;
      }
      var prev = lastIds[key] || {};
      var first = !lastIds[key];
      // ¿Lo que ya se ve es lo mismo? Entonces no se toca nada (evita saltos al recargar)
      var shown = Array.prototype.map.call(ul.querySelectorAll("li[data-id]"), function (li) { return li.getAttribute("data-id"); });
      var same = shown.length >= list.length && list.every(function (i, k) { return shown[k] === i.id; });
      if (same) { var s0 = {}; list.forEach(function (i) { s0[i.id] = 1; }); lastIds[key] = s0; return; }
      // Si la lista ya tenía titulares, su altura se mantiene: lo nuevo entra sin mover la página
      if (shown.length >= 3 && !ul.style.height) {
        ul.style.height = ul.offsetHeight + "px";
        ul.classList.add("locked");
      }
      var seen = {};
      ul.innerHTML = list.map(function (i) {
        seen[i.id] = 1;
        var isNew = !first && !prev[i.id];
        return '<li data-id="' + esc(i.id) + '"' + (isNew ? ' class="new"' : "") + '><span class="h">' + hhmm(i.date) + '</span><span class="s">' + esc(i.source) + '</span><a class="t" href="' + esc(i.link) + '" target="_blank" rel="noopener nofollow">' + esc(i.title) + "</a></li>";
      }).join("");
      lastIds[key] = seen;
    });
  }
  function pollLive() {
    fetch("/data/live.json?t=" + Date.now(), { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (j) {
      var items = j.items || [];
      renderLive(items);
      var st = $$("[data-live-status]");
      if (j.updated) st.forEach(function (s) { s.textContent = "Señal activa · actualizado a las " + hhmm(j.updated); });
      sinceLastVisit(items);
    }).catch(function () {});
  }
  if (liveLists.length) { pollLive(); setInterval(pollLive, 60000); }

  /* ---------- Desde tu última visita ---------- */
  function sinceLastVisit(items) {
    var el = $("[data-since-text]");
    if (!el || !items.length) return;
    var last = parseInt(store.get("blanc_last") || "0", 10);
    if (last) {
      var n = items.filter(function (i) { return new Date(i.date).getTime() > last; }).length;
      if (n > 0) el.textContent = n + " noticias desde tu última visita";
    }
    if (!window.__blancSet) { window.__blancSet = 1; setTimeout(function () { store.set("blanc_last", String(Date.now())); }, 15000); }
  }

  /* ---------- Contador del saqueo ---------- */
  $$("[data-counter]").forEach(function (box) {
    var rate = parseFloat(box.getAttribute("data-rate") || "0");
    var out = $("[data-counter-value]", box);
    var t0 = performance.now();
    function tick() { out.textContent = fmtCOP((performance.now() - t0) / 1000 * rate); requestAnimationFrame(tick); }
    requestAnimationFrame(tick);
  });

  /* ---------- Compartir ---------- */
  /* En el móvil abre el menú del teléfono (WhatsApp, correo, mensajes…); en el computador copia el enlace */
  function copyText(t) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t);
    return new Promise(function (ok, ko) {
      try {
        var i = document.createElement("textarea");
        i.value = t; i.setAttribute("readonly", ""); i.style.cssText = "position:fixed;top:0;left:0;opacity:0";
        document.body.appendChild(i); i.select();
        var r = document.execCommand("copy"); document.body.removeChild(i);
        if (r) ok(); else ko();
      } catch (e) { ko(); }
    });
  }
  /* Un solo botón «Compartir». En el teléfono abre la hoja de compartir del propio teléfono
     (WhatsApp, Telegram, correo… lo que la persona tenga). En el computador, o si el teléfono no puede, abre el menú. */
  var touch = !!(window.matchMedia && matchMedia("(pointer: coarse)").matches);
  $$("details[data-share]").forEach(function (box) {
    var url = box.getAttribute("data-url"), title = box.getAttribute("data-title");
    var sum = $("summary", box);
    sum.addEventListener("click", function (e) {
      if (!(navigator.share && touch) || box.open) return;
      e.preventDefault();
      navigator.share({ title: title, text: title, url: url }).catch(function (err) {
        if (!err || err.name !== "AbortError") box.open = true;
      });
    });
    $$(".share-menu a", box).forEach(function (a) { a.addEventListener("click", function () { setTimeout(function () { box.open = false; }, 300); }); });
    var cp = $("[data-copy]", box);
    if (cp) cp.addEventListener("click", function () {
      var lab = $("[data-copy-label]", cp) || cp;
      copyText(url).then(function () { lab.textContent = "¡Enlace copiado!"; }, function () { lab.textContent = "No se pudo copiar"; })
        .then(function () { setTimeout(function () { lab.textContent = "Copiar enlace"; box.open = false; }, 1500); });
    });
  });

  /* ---------- «Compartir» de una pieza (un caso, una ficha, una ayuda…) ----------
     Pedido del dueño (10 dic. 2026): que todo se pueda compartir, una cosa por una. En el teléfono abre la hoja de
     compartir del propio teléfono; en el computador, un menú pequeño debajo del botón. Manda el enlace directo (#id). */
  (function () {
    var pop = null;
    function close() { if (pop) { pop.parentNode && pop.parentNode.removeChild(pop); pop = null; } }
    function menu(btn, url, title) {
      close();
      var e = encodeURIComponent;
      pop = document.createElement("div");
      pop.className = "share-pop";
      pop.innerHTML = '<a target="_blank" rel="noopener" href="https://wa.me/?text=' + e(title + " " + url) + '"><i style="background:#25d366"></i>WhatsApp</a>' +
        '<a target="_blank" rel="noopener" href="https://t.me/share/url?url=' + e(url) + "&text=" + e(title) + '"><i style="background:#2aabee"></i>Telegram</a>' +
        '<a href="mailto:?subject=' + e(title) + "&body=" + e(title + "\n\n" + url) + '"><i style="background:#c8402a"></i>Correo</a>' +
        '<a target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=' + e(url) + '"><i style="background:#1877f2"></i>Facebook</a>' +
        '<a target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?url=' + e(url) + "&text=" + e(title) + '"><i style="background:#111"></i>X</a>' +
        '<button type="button" data-pop-copy><i style="background:#7a8696"></i><span>Copiar enlace</span></button>';
      btn.insertAdjacentElement("afterend", pop);
      var cp = pop.querySelector("[data-pop-copy]");
      cp.addEventListener("click", function () {
        var lab = cp.querySelector("span");
        copyText(url).then(function () { lab.textContent = "¡Enlace copiado!"; }, function () { lab.textContent = "No se pudo copiar"; })
          .then(function () { setTimeout(close, 1400); });
      });
      Array.prototype.forEach.call(pop.querySelectorAll("a"), function (a) { a.addEventListener("click", function () { setTimeout(close, 300); }); });
    }
    document.addEventListener("click", function (ev) {
      var t = ev.target, btn = t && t.closest ? t.closest("[data-share-item]") : null;
      if (!btn) { if (pop && !(t && t.closest && t.closest(".share-pop"))) close(); return; }
      ev.preventDefault();
      var url = btn.getAttribute("data-url"), title = btn.getAttribute("data-title");
      if (navigator.share && touch) {
        navigator.share({ title: title, text: title, url: url }).catch(function (err) {
          if (!err || err.name !== "AbortError") menu(btn, url, title);
        });
        return;
      }
      if (pop && pop.previousElementSibling === btn) { close(); return; }
      menu(btn, url, title);
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  })();

  /* ---------- Comentarios (Supabase) ---------- */
  var sb = B.supabase || {};
  var sbOn = !!(sb.url && sb.anon_key);
  function sbFetch(path, opts) {
    opts = opts || {};
    var h = { apikey: sb.anon_key, "Content-Type": "application/json" };
    if (/^eyJ/.test(sb.anon_key)) h.Authorization = "Bearer " + sb.anon_key;
    opts.headers = Object.assign(h, opts.headers || {});
    return fetch(sb.url.replace(/\/$/, "") + path, opts).then(function (r) { if (!r.ok) return r.text().then(function (t) { throw new Error(t || r.status); }); return r.status === 204 ? null : r.json(); });
  }
  function renderComments(box, rows) {
    var list = $("[data-clist]", box);
    var top = rows.filter(function (c) { return !c.parent_id; });
    var kids = {};
    rows.forEach(function (c) { if (c.parent_id) (kids[c.parent_id] = kids[c.parent_id] || []).push(c); });
    function one(c, canReply) {
      var d = new Date(c.created_at);
      var when = d.toLocaleDateString("es-CO", { day: "numeric", month: "short", year: "numeric" }) + " · " + hhmm(c.created_at);
      var h = '<li class="c-item" id="c-' + esc(c.id) + '"><span class="who">' + esc(c.name) + '</span><span class="when">' + when + '</span><div class="txt">' + esc(c.body) + "</div>" +
        '<div class="acts">' + (canReply ? '<button type="button" data-reply="' + esc(c.id) + '">Responder</button>' : "") + '<button type="button" data-report="' + esc(c.id) + '">Reportar</button></div>';
      var k = kids[c.id] || [];
      if (k.length) h += '<ul class="c-list">' + k.map(function (x) { return one(x, false); }).join("") + "</ul>";
      return h + "</li>";
    }
    list.innerHTML = top.slice().reverse().map(function (c) { return one(c, true); }).join("");
    var cnt = $("[data-ccount]", box); if (cnt) cnt.textContent = rows.length ? "(" + rows.length + ")" : "";
  }
  $$("[data-comments]").forEach(function (box) {
    var slug = box.getAttribute("data-comments");
    var form = $("[data-cform]", box), msg = $("[data-cmsg]", box);
    var replyTo = null;
    var saved = store.get("blanc_name"); if (saved) form.name.value = saved;
    if (!sbOn) {
      msg.textContent = "Los comentarios se están activando. Vuelve en unos minutos.";
      $$("input,textarea,button", form).forEach(function (e) { e.disabled = true; });
      return;
    }
    function load(cb) {
      sbFetch("/rest/v1/comments?select=id,slug,parent_id,name,body,created_at&slug=eq." + encodeURIComponent(slug) + "&approved=eq.true&order=created_at.asc&limit=500")
        .then(function (rows) { renderComments(box, rows || []); if (cb) cb(); }).catch(function () {});
    }
    load();
    box.addEventListener("click", function (e) {
      var r = e.target.getAttribute("data-reply");
      if (r) { replyTo = r; form.body.focus(); msg.textContent = "Respondiendo a un comentario · "; var c = document.createElement("button"); c.type = "button"; c.textContent = "cancelar"; c.style.cssText = "background:none;border:0;color:#c8402a;cursor:pointer;padding:0"; c.onclick = function () { replyTo = null; msg.textContent = "Sin registro. Tu comentario se publica al instante."; }; msg.appendChild(c); }
      var rep = e.target.getAttribute("data-report");
      if (rep) { sbFetch("/rest/v1/rpc/report_comment", { method: "POST", body: JSON.stringify({ p_id: rep }) }).then(function () { e.target.textContent = "Reportado. Gracias."; }, function () { e.target.textContent = "Reportado"; }); }
    });
    /* Publicar (rehecho el 10 dic. 2026, pedido del dueño: «que ponga publicado, profesional como los demás»).
       Al publicar, el formulario se cambia por un aviso verde «Tu comentario está publicado», con «Ver mi comentario»
       (que lo resalta en la lista) y «Escribir otro comentario». Sin las burbujas del navegador («Llena este campo»). */
    var done = $("[data-cdone]", box), btn = $("button[type=submit]", form), BTN = "Publicar comentario";
    var BASE = "Sin registro. Tu comentario se publica al instante.";
    function say(t, bad) { msg.textContent = t; msg.classList.toggle("err", !!bad); }
    function showForm() { if (done) done.hidden = true; form.hidden = false; say(BASE); }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var name = form.name.value.trim(), body = form.body.value.trim();
      if (form.website.value) return;
      if (name.length < 2) { say("Escribe tu nombre o un apodo para publicar.", true); form.name.focus(); return; }
      if (body.length < 3) { say("Escribe tu comentario antes de publicar.", true); form.body.focus(); return; }
      if (btn.disabled) return;
      btn.disabled = true; btn.textContent = "Publicando…"; say("Publicando…");
      store.set("blanc_name", name);
      sbFetch("/rest/v1/rpc/post_comment", { method: "POST", body: JSON.stringify({ p_slug: slug, p_name: name, p_body: body, p_parent: replyTo }) })
        .then(function (st) {
          var rev = st === "revision";
          form.body.value = ""; replyTo = null; say(BASE);
          if (done) {
            $("[data-cdone-t]", done).textContent = rev ? "Tu comentario quedó en revisión" : "Tu comentario está publicado";
            $("[data-cdone-s]", done).textContent = rev ? "Por su lenguaje o sus enlaces, lo revisamos antes de mostrarlo." : "Gracias por participar. Ya lo puede leer todo el mundo.";
            done.classList.toggle("rev", rev);
            $("[data-csee]", done).hidden = rev;
            form.hidden = true; done.hidden = false;
            try { done.scrollIntoView({ block: "nearest", behavior: "smooth" }); } catch (x) {}
          }
          load(function () {
            var items = $$(".c-item .txt", box).filter(function (x) { return x.textContent.trim() === body; });
            var mine = items.length ? items[items.length - 1].closest(".c-item") : null;
            if (mine) mine.classList.add("mine");
          });
        })
        .catch(function (err) { say(/rapido|rate/i.test(String(err)) ? "Espera un minuto antes de volver a comentar." : (/vacio/i.test(String(err)) ? "Escribe tu nombre y un comentario." : "No se pudo publicar. Revisa tu conexión e inténtalo de nuevo."), true); })
        .then(function () { btn.disabled = false; btn.textContent = BTN; });
    });
    if (done) {
      $("[data-cagain]", done).addEventListener("click", function () { showForm(); form.body.focus(); });
      $("[data-csee]", done).addEventListener("click", function (e) {
        e.preventDefault();
        var m = $(".c-item.mine", box);
        if (m) m.scrollIntoView({ behavior: "smooth", block: "center" });
      });
    }
  });

  /* ---------- «¿Cómo se arregla?»: apoyos del lector a cada cambio (Supabase) ----------
     Un apoyo por dispositivo y por cambio. Si el conteo público todavía no está activo,
     el apoyo se guarda en el dispositivo y se envía solo cuando se active. */
  var vBox = $("[data-votes]");
  if (vBox) {
    var vMine = {};
    try { vMine = JSON.parse(store.get("blanc_votos") || "{}") || {}; } catch (e) { vMine = {}; }
    var vDev = store.get("blanc_dev");
    if (!/^[a-z0-9]{16,40}$/.test(vDev || "")) {
      vDev = (Date.now().toString(36) + Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2)).slice(0, 28);
      store.set("blanc_dev", vDev);
    }
    var vLive = false, vStatus = $("[data-vstatus]", vBox);
    /* El aviso sale justo debajo del botón que se tocó */
    var vSay = function (t, b) {
      var host = b && b.closest(".fix-vote"), m = host && host.querySelector(".fix-msg");
      if (host && !m) { m = document.createElement("p"); m.className = "fix-msg"; m.setAttribute("role", "status"); host.appendChild(m); }
      if (m) m.textContent = t; else if (vStatus) { vStatus.textContent = t; vStatus.hidden = false; }
    };
    var vSave = function () { store.set("blanc_votos", JSON.stringify(vMine)); };
    var vPaint = function (counts) {
      $$("[data-vote]", vBox).forEach(function (b) {
        var id = b.getAttribute("data-vote"), mine = !!vMine[id];
        b.classList.toggle("done", mine);
        b.disabled = mine;
        b.textContent = mine ? "✓ Ya lo apoyaste" : "Apoyo este cambio";
        var c = $('[data-vcount="' + id + '"]', vBox);
        if (c && counts) { var n = +counts[id] || 0; c.textContent = n === 1 ? "1 persona lo apoya" : n.toLocaleString("es-CO") + " personas lo apoyan"; }
      });
    };
    var vSend = function (id) { return sbFetch("/rest/v1/rpc/cast_vote", { method: "POST", body: JSON.stringify({ p_item: id, p_device: vDev }) }); };
    var vCounts = function () {
      return sbFetch("/rest/v1/rpc/vote_counts", { method: "POST", body: "{}" }).then(function (rows) {
        var c = {}; (rows || []).forEach(function (r) { c[r.item] = r.n; });
        vLive = true; vPaint(c);
      });
    };
    vPaint(null);
    if (sbOn) {
      vCounts().then(function () {
        var pend = Object.keys(vMine).filter(function (k) { return vMine[k] === "p"; });
        if (!pend.length) return;
        return Promise.all(pend.map(function (k) { return vSend(k).then(function () { vMine[k] = 1; }, function () {}); }))
          .then(function () { vSave(); return vCounts(); });
      }).catch(function () { vLive = false; });
    }
    vBox.addEventListener("click", function (e) {
      var b = e.target.closest && e.target.closest("[data-vote]");
      if (!b || b.disabled) return;
      var id = b.getAttribute("data-vote");
      b.disabled = true;
      var local = function () {
        vMine[id] = "p"; vSave(); vPaint(null);
        vSay("Tu apoyo quedó guardado en este dispositivo. El conteo público se está activando: se sumará solo cuando abra.", b);
      };
      if (!sbOn || !vLive) { local(); return; }
      vSend(id).then(function () { vMine[id] = 1; vSave(); return vCounts(); }, function (err) {
        if (/rapido/i.test(String(err))) { b.disabled = false; vSay("Hay demasiados apoyos seguidos desde esta conexión. Inténtalo más tarde.", b); }
        else local();
      });
    });
  }

  /* ---------- Buscador ---------- */
  var sIn = $("[data-search]");
  if (sIn) {
    var res = $("[data-search-results]"), idx = [];
    var q0 = new URLSearchParams(location.search).get("q"); if (q0) sIn.value = q0;
    var norm = function (s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };
    var run = function () {
      var q = norm(sIn.value.trim());
      if (!q) { res.innerHTML = ""; return; }
      var words = q.split(/\s+/);
      var hits = idx.filter(function (a) { var t = norm(a.t + " " + a.d + " " + a.s); return words.every(function (w) { return t.indexOf(w) > -1; }); });
      res.innerHTML = hits.length ? hits.map(function (a) { return '<li><a href="' + a.u + '">' + esc(a.t) + '</a><span class="s">' + esc(a.s) + " · " + esc(a.f) + "</span></li>"; }).join("") : '<li class="empty-live">Sin resultados. Prueba otra palabra.</li>';
    };
    fetch("/data/search.json").then(function (r) { return r.json(); }).then(function (j) { idx = j; run(); });
    sIn.addEventListener("input", run);
  }

  /* ---------- App instalable ---------- */
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js", { updateViaCache: "none" }).then(function (reg) { document.addEventListener("visibilitychange", function () { if (!document.hidden) { try { reg.update(); } catch (e) {} } }); }).catch(function () {}); });
  }
  /* Aviso «Blanc en tu pantalla de inicio» (pedido del dueño, 10 dic. 2026: que no le salga a quien ya la tiene).
     - Dentro de la app instalada no sale nunca, y queda apuntado. En Android y en el computador la app comparte
       los datos con el navegador, así que allí tampoco vuelve a salir.
     - En Android y en el computador solo sale si el navegador avisa de que se puede instalar: si ya está, no avisa.
     - En el iPhone, Safari no deja saber si ya está en la pantalla de inicio (la app guarda sus datos aparte).
       Por eso sale como mucho una vez al mes, con «Ya la tengo instalada» para no verlo más.
     - En los navegadores de Instagram, Facebook, TikTok o Google no sale: allí no se puede instalar. */
  var deferred = null, tip = null;
  function mq(q) { return !!(window.matchMedia && window.matchMedia(q).matches); }
  var standalone = mq("(display-mode: standalone)") || mq("(display-mode: fullscreen)") || mq("(display-mode: minimal-ui)") || mq("(display-mode: window-controls-overlay)") || window.navigator.standalone === true;
  if (standalone) store.set("blanc_tip", "app");
  var tipMark = store.get("blanc_tip") || "";
  var ua = navigator.userAgent || "";
  var isIOS = (/iphone|ipad|ipod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) && !window.MSStream;
  var inApp = /FBAN|FBAV|FB_IAB|Instagram|musical_ly|Bytedance|TikTok|Snapchat|Pinterest|LinkedInApp|GSA\/|Line\//i.test(ua);
  var canShow = !standalone && !inApp && tipMark !== "app" && tipMark !== "ya" && (Date.now() - (parseInt(tipMark, 10) || 0) > 30 * 864e5);
  function hideTip() { if (tip) tip.classList.remove("show"); }
  function showTip(ios) {
    if (!canShow || tip) return;
    tip = document.createElement("div");
    tip.className = "install-tip";
    tip.setAttribute("role", "dialog");
    tip.setAttribute("aria-label", "Instalar Blanc");
    tip.innerHTML = '<img src="/static/icon-192.png" alt=""><div><b>Blanc en tu pantalla de inicio</b><br><span>' +
      (ios ? 'Toca <b>Compartir</b> <span aria-hidden="true">⬆︎</span> y luego <b>«Añadir a pantalla de inicio»</b>.' : 'Instálalo como una app: abre al instante y sin barra del navegador.') +
      '</span><br><button class="ya" type="button" data-ya>Ya la tengo instalada</button></div>' +
      (ios ? '' : '<button class="go" type="button" data-go>Instalar</button>') +
      '<button class="x" type="button" aria-label="Cerrar">×</button>';
    document.body.appendChild(tip);
    store.set("blanc_tip", String(Date.now()));   /* apuntado al salir: no vuelve en 30 días aunque no se toque */
    tip.classList.add("show");
    $(".x", tip).onclick = hideTip;
    $("[data-ya]", tip).onclick = function () { store.set("blanc_tip", "ya"); hideTip(); };
    var go = $("[data-go]", tip);
    if (go) go.onclick = function () {
      if (!deferred) { hideTip(); return; }
      deferred.prompt();
      deferred.userChoice.then(function (c) { if (c && c.outcome === "accepted") store.set("blanc_tip", "app"); }).finally(function () { hideTip(); deferred = null; });
    };
  }
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); deferred = e;
    if (canShow) setTimeout(function () { showTip(false); }, 8000);
  });
  window.addEventListener("appinstalled", function () { store.set("blanc_tip", "app"); hideTip(); });
  if (isIOS && canShow) setTimeout(function () { showTip(true); }, 9000);
}
if (document.prerendering) { document.addEventListener("prerenderingchange", boot, { once: true }); } else { boot(); }

/* Modo día / noche */
(function () {
  var root = document.documentElement, KEY = "blanc-tema";
  var meta = document.querySelector('meta[name="theme-color"]');
  function apply(t) {
    root.setAttribute("data-theme", t);
    if (meta) meta.setAttribute("content", t === "dark" ? "#0e141b" : "#ffffff");
    var cs = document.querySelector('meta[name="color-scheme"]');
    if (cs) cs.setAttribute("content", t);
    var lab = document.querySelectorAll("[data-theme-label]");
    for (var i = 0; i < lab.length; i++) lab[i].textContent = t === "dark" ? "Día" : "Noche";
    var b = document.querySelectorAll("[data-theme-toggle]");
    for (var j = 0; j < b.length; j++) b[j].setAttribute("aria-pressed", t === "dark" ? "true" : "false");
  }
  function current() { return root.getAttribute("data-theme") === "dark" ? "dark" : "light"; }
  apply(current());
  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-theme-toggle]");
    if (!btn) return;
    var t = current() === "dark" ? "light" : "dark";
    try { localStorage.setItem(KEY, t); } catch (err) {}
    apply(t);
  });
  try {
    var mq = matchMedia("(prefers-color-scheme: dark)");
    var onChange = function (ev) { var saved = null; try { saved = localStorage.getItem(KEY); } catch (err) {} if (!saved) apply(ev.matches ? "dark" : "light"); };
    if (mq.addEventListener) mq.addEventListener("change", onChange); else if (mq.addListener) mq.addListener(onChange);
  } catch (err) {}
})();

/* Botón «Volver»: regresa a la página anterior del diario; si no hay, va a la sección o portada */
document.addEventListener("click", function (e) {
  var b = e.target.closest && e.target.closest("[data-back]");
  if (!b) return;
  var ref = document.referrer || "";
  if (ref.indexOf(location.origin) === 0 && history.length > 1) { e.preventDefault(); history.back(); }
});

/* «¿Adivinas?»: el lector responde antes de leer y ve la respuesta con su explicación */
document.addEventListener("click", function (e) {
  var b = e.target.closest && e.target.closest("[data-quiz] button[data-i]");
  if (!b) return;
  var q = b.closest("[data-quiz]");
  if (q.classList.contains("done")) return;
  var ok = +q.getAttribute("data-ok"), i = +b.getAttribute("data-i");
  q.classList.add("done");
  Array.prototype.forEach.call(q.querySelectorAll("button[data-i]"), function (x) {
    var j = +x.getAttribute("data-i");
    x.disabled = true;
    if (j === ok) x.classList.add("ok"); else if (x === b) x.classList.add("bad");
  });
  var r = q.querySelector("[data-res]");
  r.textContent = i === ok ? "¡Acertaste!" : "No era esa. La respuesta correcta está en verde.";
  r.hidden = false;
  q.querySelector("[data-exp]").hidden = false;
  var s = q.querySelector("[data-qshare]"); if (s) s.hidden = false;
  q.classList.add(i === ok ? "right" : "wrong");
  /* El reto de hoy: al terminar todas las preguntas, puntaje y botón para retar a los amigos */
  var R = q.closest("[data-reto]");
  if (!R) return;
  var total = +R.getAttribute("data-total"), done = R.querySelectorAll("[data-quiz].done").length;
  if (done < total) return;
  var right = R.querySelectorAll("[data-quiz].right").length;
  var msg = right === total ? "¡Perfecto! " : (right * 2 >= total ? "¡Bien! " : "Mañana hay revancha. ");
  R.querySelector("[data-reto-score]").textContent = msg + "Acertaste " + right + " de " + total + ".";
  var url = R.getAttribute("data-url");
  R.querySelector("[data-reto-share]").href = "https://wa.me/?text=" + encodeURIComponent("Saqué " + right + " de " + total + " en el reto de hoy de Blanc International. ¿Me ganas? " + url);
  R.querySelector("[data-reto-res]").hidden = false;
});

/* Ideas para empezar un comentario: un toque y el lector solo tiene que terminar la frase */
document.addEventListener("click", function (e) {
  var b = e.target.closest && e.target.closest("[data-cstart]");
  if (!b) return;
  var f = b.closest("form"), ta = f && f.querySelector("textarea");
  if (!ta) return;
  ta.value = b.getAttribute("data-cstart");
  ta.focus();
  try { ta.setSelectionRange(ta.value.length, ta.value.length); } catch (err) {}
});

/* Versión nueva del diario (cambiado el 10 dic. 2026). Antes la portada se recargaba sola al ver una versión
   nueva; con el diario publicando cada 2 minutos, en la app instalada eso podía repetirse sin parar (la página
   «temblaba» y no dejaba leer). Ahora nunca se recarga sola: si hay una edición más nueva, sale arriba un aviso
   pequeño, «Hay noticias nuevas · Actualizar», y solo se recarga si el lector lo toca. El minuto a minuto se
   actualiza solo, sin recargar. */
(function () {
  var meta = document.querySelector('meta[name="blanc-build"]');
  if (!meta) return;
  var mine = meta.content, hiddenAt = 0, busy = false, shown = false, lastCheck = 0;
  /* Al volver a la app tras unos minutos fuera, la portada se pone al día sola (pedido del dueño, 10 dic. 2026:
     «que se actualice solo, automático»). Con freno: como mucho una recarga sola cada 10 minutos, así una copia
     vieja del servidor nunca puede volver a crear el bucle que hacía temblar la página. Leyendo, nunca. */
  var FUERA = 3 * 60 * 1000, FRENO = 10 * 60 * 1000;
  function puedeSola() {
    try { return Date.now() - (+sessionStorage.getItem("blanc_auto") || 0) > FRENO; } catch (e) { return false; }
  }
  function ponerAlDia(sola) {
    try { sessionStorage.setItem("blanc_fresh", "nueva"); if (sola) sessionStorage.setItem("blanc_auto", String(Date.now())); } catch (e) {}
    location.replace(location.pathname + "?r=" + Date.now() + location.hash);
  }
  if (/[?&]r=\d+/.test(location.search)) {
    try { history.replaceState(null, "", location.pathname + location.hash); } catch (e) {}
  }
  function offer() {
    if (shown) return;
    shown = true;
    var b = document.createElement("button");
    b.type = "button"; b.className = "newer";
    b.innerHTML = '<i aria-hidden="true"></i>Hay noticias nuevas · <b>Actualizar</b>';
    b.onclick = function () { ponerAlDia(false); };
    document.body.appendChild(b);
    requestAnimationFrame(function () { b.classList.add("show"); });
  }
  function check(sola) {
    if (shown && sola && puedeSola()) { ponerAlDia(true); return; }
    if (busy || shown || (navigator.onLine === false) || Date.now() - lastCheck < 60000) return;
    busy = true; lastCheck = Date.now();
    fetch("/version.json?t=" + Date.now(), { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (v) {
        busy = false;
        if (!v || !v.build || v.build <= mine) return;     /* solo si es más nueva, nunca por una copia vieja */
        var p = location.pathname.split("/").filter(Boolean);
        if (!(p.length <= 1 || p[0] === "tema")) return;
        if (sola && puedeSola()) ponerAlDia(true); else offer();
      })
      .catch(function () { busy = false; });
  }
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) { hiddenAt = Date.now(); return; }
    var fuera = hiddenAt ? Date.now() - hiddenAt : 0;
    if (fuera > 45000) check(fuera > FUERA);
  });
  window.addEventListener("pageshow", function (e) { if (e.persisted) check(); });
})();

/* Menús desplegables («Secciones» en el móvil y «Compartir»): se cierran al tocar fuera o con Escape */
document.addEventListener("click", function (e) {
  Array.prototype.forEach.call(document.querySelectorAll(".navmore[open],details.share-box[open]"), function (d) {
    if (!d.contains(e.target)) d.removeAttribute("open");
  });
});
document.addEventListener("keydown", function (e) {
  if (e.key !== "Escape") return;
  Array.prototype.forEach.call(document.querySelectorAll(".navmore[open],details.share-box[open]"), function (d) { d.removeAttribute("open"); });
});

/* ---------- Blanc en movimiento: franjas que se encienden, bloques que suben y cifras que cuentan ----------
   Sin JavaScript, o si el lector pide menos movimiento, no se hace nada de esto: todo se ve completo y quieto. */
(function () {
  var html = document.documentElement;
  var reduce = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
  function vh() { return window.innerHeight || html.clientHeight; }

  /* Barra de lectura (solo en las noticias) */
  var art = document.querySelector("article.art");
  if (art) {
    var bar = document.createElement("div");
    bar.className = "readbar"; bar.setAttribute("aria-hidden", "true"); bar.innerHTML = "<i></i>";
    document.body.appendChild(bar);
    var fill = bar.firstChild, t1 = false;
    var upd = function () {
      t1 = false;
      var r = art.getBoundingClientRect(), total = r.height - vh() * 0.6;
      var k = total > 0 ? Math.min(1, Math.max(0, -r.top / total)) : 0;
      fill.style.transform = "scaleX(" + k.toFixed(4) + ")";
    };
    window.addEventListener("scroll", function () { if (!t1) { t1 = true; requestAnimationFrame(upd); } }, { passive: true });
    upd();
  }

  if (reduce || !("IntersectionObserver" in window) || !window.requestAnimationFrame) return;
  html.classList.add("fx");

  /* 1) Franjas de color: se encienden una sola vez, al llegar al centro de la pantalla */
  var scenes = [].slice.call(document.querySelectorAll(".scene[data-scene]"));
  function light(el, quick) {
    if (el.classList.contains("lit")) return;
    if (!quick) { el.classList.add("lighting"); setTimeout(function () { el.classList.remove("lighting"); }, 1200); }
    el.classList.add("lit");
  }
  if (scenes.length) {
    scenes.forEach(function (el) { if (el.getBoundingClientRect().top < vh() * 0.4) light(el, true); });
    var sio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { sio.unobserve(e.target); light(e.target); } });
    }, { rootMargin: "-38% 0px -38% 0px", threshold: 0 });
    scenes.forEach(function (el) { if (!el.classList.contains("lit")) sio.observe(el); });
    /* El color de la barra del navegador acompaña a la franja que está en el centro */
    var meta = document.querySelector('meta[name="theme-color"]');
    var cols = { gold: "#f2c230", blue: "#0f2250", night: "#0a0f1e" }, t2 = false;
    var base = function () { return html.getAttribute("data-theme") === "dark" ? "#0e141b" : "#ffffff"; };
    var last = base();
    var tc = function () {
      t2 = false;
      var c = vh() / 2, col = "";
      for (var i = 0; i < scenes.length; i++) {
        var r = scenes[i].getBoundingClientRect();
        if (r.top <= c && r.bottom > c && scenes[i].classList.contains("lit")) col = cols[scenes[i].getAttribute("data-scene")] || "";
      }
      if (!col) col = base();
      if (col !== last && meta) { meta.setAttribute("content", col); last = col; }
    };
    window.addEventListener("scroll", function () { if (!t2) { t2 = true; requestAnimationFrame(tc); } }, { passive: true });
  }

  /* 2) Los bloques suben suavemente al aparecer. Solo se preparan los que están más abajo de la pantalla:
        lo que ya se ve no se toca nunca. Al terminar se quitan las clases y todo queda como antes. */
  var SEL = ".sec-head,.grid>.card,.headlines>li,.sab,.fixcard,.fixband-head,.reto-head,.reto-list>li,.counter>div,.ed-switch,.art .box,.art-cover,.simple li,.art-photo,.glos,.share-end," +
            /* Como en la página de La Gran Colombia: el texto de las noticias y de las páginas aparece a medida que se baja */
            ".body>p,.body>h3,.body>ul,.body>ol,.body>table,.body>.table-wrap,.body>figure,.body>blockquote,.body>hr,.adivina,.comments,.sources,.related>li";
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      var el = e.target; io.unobserve(el); el.classList.add("in");
      setTimeout(function () { el.classList.remove("rv", "in"); el.style.transitionDelay = ""; }, 1400);
    });
  }, { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });
  var H = vh();
  [].forEach.call(document.querySelectorAll(SEL), function (el) {
    var r = el.getBoundingClientRect();
    if (r.top < H || !r.width) return;
    /* El texto corrido entra sin esperas (se lee de corrido); las tarjetas, en escalera */
    if (!(el.parentNode && el.parentNode.classList && el.parentNode.classList.contains("body"))) {
      var i = 0, p = el.previousElementSibling;
      while (p) { i++; p = p.previousElementSibling; }
      if (i % 4) el.style.transitionDelay = (i % 4) * 70 + "ms";
    }
    el.classList.add("rv"); io.observe(el);
  });

  /* 2b) Los títulos grandes entran palabra por palabra, como en la página del movimiento */
  var wio = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      var el = e.target; wio.unobserve(el); el.classList.add("wv");
      setTimeout(function () { el.classList.add("done"); }, 2200);
    });
  }, { rootMargin: "0px 0px -12% 0px", threshold: 0.2 });
  [].forEach.call(document.querySelectorAll(".scene h2,.sec-head h2,.body>h2"), function (el) {
    var r = el.getBoundingClientRect();
    if (r.top < H || !r.width || el.querySelector("svg,img,input,button")) return;
    var n = 0;
    (function wrap(node) {
      [].slice.call(node.childNodes).forEach(function (c) {
        if (c.nodeType === 3) {
          var parts = c.nodeValue.split(/(\s+)/), frag = document.createDocumentFragment();
          parts.forEach(function (t) {
            if (!t) return;
            if (/^\s+$/.test(t)) { frag.appendChild(document.createTextNode(t)); return; }
            var w = document.createElement("span"); w.className = "w"; w.textContent = t;
            w.style.transitionDelay = Math.min(n++, 14) * 55 + "ms"; frag.appendChild(w);
          });
          node.replaceChild(frag, c);
        } else if (c.nodeType === 1) wrap(c);
      });
    })(el);
    if (n) { el.classList.add("words"); wio.observe(el); }
  });

  /* 3) Cifras que cuentan hasta su valor, una sola vez. Al terminar queda el texto original, exacto. */
  var NUM = /^(\D*?)(\d{1,3}(?:\.\d{3})+|\d+)(,\d+)?/;
  function fmt(n, dec) {
    var p = n.toFixed(dec).split(".");
    p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return p.join(",");
  }
  function prepare(el) {
    var node = el.firstChild;
    if (!node || node.nodeType !== 3) return null;
    var txt = node.nodeValue, m = NUM.exec(txt);
    if (!m) return null;
    var dec = m[3] ? m[3].length - 1 : 0;
    var val = parseFloat(m[2].replace(/\./g, "") + (m[3] ? "." + m[3].slice(1) : ""));
    if (!(val >= 10)) return null;
    if (!m[3] && m[2].indexOf(".") < 0 && val >= 1900 && val <= 2100) return null;   // un año no se cuenta
    var fin = m[2] + (m[3] || "");
    if (fmt(val, dec) !== fin) return null;                                           // si no se puede reproducir exacto, no se toca
    var span = document.createElement("span");
    span.className = "cnt"; span.textContent = fin;
    el.insertBefore(document.createTextNode(m[1]), node); el.insertBefore(span, node);
    node.nodeValue = txt.slice(m[0].length);
    var w = span.getBoundingClientRect().width;                                       // ancho final: así nada se mueve mientras cuenta
    if (w) span.style.minWidth = w.toFixed(1) + "px";
    return { span: span, val: val, dec: dec, fin: fin };
  }
  function count(c) {
    var t0 = null, D = 1100;
    (function step(now) {
      if (t0 === null) t0 = now;
      var k = Math.min(1, (now - t0) / D), e = 1 - Math.pow(1 - k, 4);
      if (k < 1) { c.span.textContent = fmt(c.val * e, c.dec); requestAnimationFrame(step); }
      else { c.span.textContent = c.fin; c.span.style.minWidth = ""; }
    })(performance.now());
  }
  var cio = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      cio.unobserve(e.target);
      var c = prepare(e.target);
      if (c) { c.span.textContent = fmt(0, c.dec); setTimeout(function () { count(c); }, 180); }
    });
  }, { threshold: 0.6 });
  [].forEach.call(document.querySelectorAll(".hd-num,.art-cover .fn,.fixcard .n,.sab .n"), function (el) { cio.observe(el); });
})();



/* ---------- Actualizar como en las mejores apps ----------
   1) Al recargar, un aviso corto arriba dice «Actualizado» y la hora: el lector sabe que ve lo último.
   2) En la app instalada, tirar hacia abajo desde arriba recarga la página, con un indicador propio. */
(function () {
  var KEY = "blanc_fresh";
  function hhmm() {
    try { return new Date().toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit", hour12: false }); } catch (e) { return ""; }
  }
  function toast(txt) {
    var el = document.createElement("div");
    el.className = "fresh"; el.setAttribute("role", "status");
    el.innerHTML = "<i></i><span></span>"; el.lastChild.textContent = txt;
    document.body.appendChild(el);
    requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add("on"); }); });
    setTimeout(function () { el.classList.remove("on"); setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 600); }, 2800);
  }
  var flag = null;
  try { flag = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (e) {}
  var nav = (window.performance && performance.getEntriesByType && performance.getEntriesByType("navigation")[0]) || {};
  if (flag || nav.type === "reload") {
    var say = function () { setTimeout(function () { toast((flag === "nueva" ? "Edición nueva · " : "Actualizado · ") + hhmm()); }, 300); };
    if (document.readyState === "complete") say(); else window.addEventListener("load", say);
  }

  var standalone = !!((window.matchMedia && matchMedia("(display-mode: standalone)").matches) || navigator.standalone === true);
  if (!standalone || !("ontouchstart" in window)) return;   // en el navegador ya existe el gesto propio del navegador
  var ind = document.createElement("div");
  ind.className = "ptr"; ind.setAttribute("aria-hidden", "true");
  ind.innerHTML = '<svg viewBox="0 0 36 36" fill="none" stroke-width="4" stroke-linecap="round"><path d="M18 4a14 14 0 0 1 14 14" stroke="#f2c230"/><path d="M32 18a14 14 0 0 1-14 14" stroke="#2b57c8"/><path d="M18 32A14 14 0 0 1 4 18" stroke="#e2313f"/></svg>';
  document.body.appendChild(ind);
  var HID = 60, MAX = 104, GO = 68, x0 = 0, y0 = null, pull = 0, armed = false, busy = false, mine = false;
  function top() { return (window.scrollY || document.documentElement.scrollTop || 0) <= 0; }
  function place(p, anim) {
    ind.style.transition = anim ? "transform .3s, opacity .3s" : "none";
    ind.style.opacity = p > 6 ? Math.min(1, p / 36) : 0;
    ind.style.transform = "translateY(" + (p ? p + HID : 0) + "px) rotate(" + Math.round(p * 3.4) + "deg) scale(" + (armed ? 1.14 : 1) + ")";
  }
  window.addEventListener("touchstart", function (e) {
    y0 = null; mine = false;
    if (busy || e.touches.length !== 1 || !top()) return;
    if (e.target.closest && e.target.closest(".navpanel,.share-menu,input,textarea,select,[data-quiz]")) return;
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; pull = 0; armed = false;
  }, { passive: true });
  window.addEventListener("touchmove", function (e) {
    if (y0 === null || busy) return;
    var dx = e.touches[0].clientX - x0, dy = e.touches[0].clientY - y0;
    if (!mine) {
      if (dy > 10 && dy > Math.abs(dx) * 1.5 && top()) mine = true;      // solo si de verdad tira hacia abajo
      else { if (dy < -6 || Math.abs(dx) > 14) y0 = null; return; }
    }
    if (e.cancelable) e.preventDefault();
    pull = Math.max(0, Math.min(MAX, (dy - 10) * 0.5)); armed = pull >= GO; place(pull, false);
  }, { passive: false });
  function end() {
    if (y0 === null || busy || !mine) { y0 = null; return; }
    y0 = null; mine = false;
    if (!armed) { pull = 0; place(0, true); return; }
    busy = true; armed = false;
    ind.style.transition = "transform .2s"; ind.style.opacity = 1; ind.style.transform = "translateY(" + (HID + 58) + "px)"; ind.classList.add("spin");
    try { sessionStorage.setItem(KEY, "1"); } catch (e2) {}
    setTimeout(function () { location.reload(); }, 480);
  }
  window.addEventListener("touchend", end);
  window.addEventListener("touchcancel", end);
})();

/* ---------- Hora exacta de Colombia, debajo de la fecha (se mueve sola cada segundo) ---------- */
(function () {
  var box = document.querySelector("[data-clock]"), out = document.querySelector("[data-clock-t]");
  if (!box || !out) return;
  var fmt;
  try { fmt = new Intl.DateTimeFormat("es-CO", { timeZone: "America/Bogota", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }); } catch (e) { return; }
  function tick() { out.textContent = fmt.format(new Date()).replace(/^24/, "00"); }
  tick(); box.hidden = false;
  setInterval(tick, 1000);
})();

/* Ayudas, convocatorias y leyes: filtro por tipo y por región, de 30 en 30 */
(function(){
  var box=document.querySelector('[data-of]'); if(!box) return;
  var items=[].slice.call(box.querySelectorAll('.of-list li')); var btns=[].slice.call(box.querySelectorAll('[data-f]'));
  var sel=box.querySelector('[data-r]'); var empty=box.querySelector('[data-of-empty]'); var more=box.querySelector('[data-of-more]');
  var f='all', PAGE=30, limit=PAGE;
  function apply(){ var r=sel?sel.value:''; var n=0;
    items.forEach(function(li){ var ok=(f==='all'||li.dataset.cat===f)&&(!r||li.dataset.reg===r); if(ok) n++; li.hidden=!ok||n>limit; });
    if(more){ more.hidden=n<=limit; more.textContent='Ver más avisos ('+(n-limit)+' más)'; }
    if(empty) empty.hidden=n>0||!items.length; }
  function pick(v){ f=v; limit=PAGE; btns.forEach(function(x){ var on=x.dataset.f===v; x.classList.toggle('on',on); x.setAttribute('aria-pressed',on?'true':'false'); }); }
  btns.forEach(function(b){ b.addEventListener('click',function(){ pick(b.dataset.f); apply(); }); });
  if(sel) sel.addEventListener('change',function(){ if(sel.value) pick('all'); else limit=PAGE; apply(); });
  if(more) more.addEventListener('click',function(){ limit+=PAGE; apply(); });
  apply();
})();

/* Última hora: si la página quedó guardada y ya pasó su hora, la franja y la etiqueta se quitan solas */
(function () {
  var now = Date.now();
  Array.prototype.forEach.call(document.querySelectorAll(".breaking[data-until], .uh-badge[data-until]"), function (el) {
    var t = Date.parse(el.getAttribute("data-until"));
    if (t && now > t) el.parentNode.removeChild(el);
  });
})();

/* «Enviar el vídeo» (pedido del dueño, 10 dic. 2026: «los vídeos se deben poder enviar»).
   En el teléfono manda el archivo del vídeo (WhatsApp, Telegram…); si el teléfono no deja mandar archivos,
   manda el enlace de la noticia; en el computador descarga el vídeo. El archivo se prepara al tocar
   (o antes, si el lector ya le dio a reproducir): el iPhone solo abre «Compartir» justo después del toque. */
(function () {
  var figs = document.querySelectorAll("[data-vid]");
  if (!figs.length) return;
  function prep(fig) {
    if (fig._file) return fig._file;
    var src = fig.getAttribute("data-vid"), name = fig.getAttribute("data-vid-name") || "blanc.mp4";
    fig._file = fetch(src, { credentials: "same-origin" }).then(function (r) { if (!r.ok) throw new Error("vídeo"); return r.blob(); })
      .then(function (b) { var f = new File([b], name, { type: "video/mp4" }); fig._ready = f; return f; })
      .catch(function (e) { fig._file = null; throw e; });
    return fig._file;
  }
  function pageUrl() { return location.origin + location.pathname; }
  function save(f) { var a = document.createElement("a"); a.href = URL.createObjectURL(f); a.download = f.name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000); }
  function send(fig, btn, f) {
    var title = fig.getAttribute("data-vid-title") || document.title;
    var text = title + " · " + pageUrl();
    var touch = window.matchMedia && matchMedia("(pointer: coarse)").matches;
    if (touch && navigator.canShare && navigator.canShare({ files: [f] })) return navigator.share({ files: [f], title: title, text: text });
    if (touch && navigator.share) return navigator.share({ title: title, text: title, url: pageUrl() });
    save(f); return Promise.resolve();
  }
  for (var i = 0; i < figs.length; i++) (function (fig) {
    var btn = fig.querySelector("[data-vid-send]"), video = fig.querySelector("video");
    if (!btn) return;
    var label = btn.querySelector("span");
    var base = label.textContent;
    if (video) video.addEventListener("play", function () { prep(fig).catch(function () {}); }, { once: true });
    btn.addEventListener("click", function () {
      if (fig._ready) {
        send(fig, btn, fig._ready).catch(function () {}).then(function () { label.textContent = base; });
        return;
      }
      btn.disabled = true; label.textContent = "Preparando el vídeo…";
      prep(fig).then(function (f) {
        btn.disabled = false;
        return send(fig, btn, f).then(function () { label.textContent = base; }, function (err) {
          /* el iPhone pide un toque nuevo si el vídeo tardó en prepararse */
          label.textContent = (err && err.name === "NotAllowedError") ? "Listo: toca para enviar" : base;
        });
      }).catch(function () {
        btn.disabled = false; label.textContent = base;
        if (navigator.share) navigator.share({ title: document.title, url: pageUrl() }).catch(function () {});
      });
    });
  })(figs[i]);
})();

/* Menú «Secciones» a pantalla completa: mientras está abierto, la página de atrás no se mueve */
(function () {
  var d = document.querySelector("details.navmore");
  if (!d) return;
  function sync() { document.documentElement.classList.toggle("menu-open", d.open); }
  d.addEventListener("toggle", sync);
  document.addEventListener("click", function (e) {
    var x = e.target.closest && e.target.closest("[data-np-close]");
    if (x) { e.preventDefault(); d.removeAttribute("open"); sync(); }
  });
  window.addEventListener("pageshow", function () { if (d.open) { d.removeAttribute("open"); } sync(); });
})();


/* Letra más grande (11 dic. 2026): el botón «A+» pasa por normal, grande y muy grande, y el teléfono lo recuerda. */
(function(){
  var orden=["","g","xg"], nombres={"":"normal","g":"grande","xg":"muy grande"};
  var v=document.documentElement.getAttribute("data-letra")||"";
  function pinta(){
    var b=document.querySelectorAll("[data-letra-toggle]");
    for(var i=0;i<b.length;i++){
      b[i].setAttribute("aria-label","Tamaño de la letra: "+nombres[v]+". Toca para cambiarlo");
      b[i].setAttribute("aria-pressed",v?"true":"false");
      var s=b[i].querySelector("[data-letra-label]");
      if(s){s.textContent=v==="xg"?"Letra muy grande":v==="g"?"Letra grande":"Letra";}
    }
  }
  pinta();
  document.addEventListener("click",function(e){
    var btn=e.target.closest&&e.target.closest("[data-letra-toggle]");
    if(!btn){return;}
    v=orden[(orden.indexOf(v)+1)%3];
    if(v){document.documentElement.setAttribute("data-letra",v);}else{document.documentElement.removeAttribute("data-letra");}
    try{localStorage.setItem("blanc-letra",v);}catch(err){}
    pinta();
  });
})();

/* Fichas con lista (pedido del dueño, 11 dic. 2026): una noticia con varias fichas (los presidentes). Arriba sale la lista
   de TODAS como botones grandes; al tocar una se abre su ficha debajo, y desde la ficha se vuelve a la lista o se pasa a la
   siguiente. En el texto: cada ficha empieza con <div class="ficha-corte" id="…" data-nombre="…" data-largo="…" data-sub="…"></div>;
   las que aún no están van como <div class="ficha-pronto" data-largo="…" data-sub="…"></div>; y todo termina con
   <div class="ficha-fin"></div>. Sin JavaScript se ven todas las fichas seguidas. */
(function(){
  var marcas=[].slice.call(document.querySelectorAll(".body .ficha-corte, .body .ficha-pronto"));
  var cortes=marcas.filter(function(m){return m.classList.contains("ficha-corte");});
  if(cortes.length<1)return;
  var cuerpo=cortes[0].parentNode,secs=[],filas=[];
  marcas.forEach(function(c){
    var largo=c.getAttribute("data-largo")||c.getAttribute("data-nombre")||"",sub=c.getAttribute("data-sub")||"";
    if(c.classList.contains("ficha-pronto")){filas.push({largo:largo,sub:sub,sec:null});return;}
    var s=document.createElement("section");s.className="ficha";s.id=c.id;c.removeAttribute("id");
    s.setAttribute("data-nombre",c.getAttribute("data-nombre")||largo);
    cuerpo.insertBefore(s,c);var n=c.nextSibling;
    while(n&&!(n.nodeType===1&&n.classList&&(n.classList.contains("ficha-corte")||n.classList.contains("ficha-pronto")||n.classList.contains("ficha-fin")))){var sig=n.nextSibling;s.appendChild(n);n=sig;}
    cuerpo.removeChild(c);secs.push(s);filas.push({largo:largo,sub:sub,sec:s});
  });
  var lista=document.createElement("ol");lista.className="ficha-lista";
  var bots=[];
  filas.forEach(function(f){
    var li=document.createElement("li"),b=document.createElement("button");b.type="button";
    b.appendChild(document.createTextNode(f.largo));
    var sm=document.createElement("small");sm.textContent=f.sub;b.appendChild(sm);
    var ir=document.createElement("i");ir.setAttribute("aria-hidden","true");b.appendChild(ir);
    if(f.sec){ir.textContent="Leer su ficha →";var k=secs.indexOf(f.sec);b.addEventListener("click",function(){ver(k,true);});bots[k]=b;}
    else{ir.textContent="Próximamente";b.disabled=true;}
    li.appendChild(b);lista.appendChild(li);
  });
  cuerpo.insertBefore(lista,secs[0]);
  var fuera=[].slice.call(cuerpo.children).filter(function(el){return secs.indexOf(el)<0;});
  secs.forEach(function(s,i){
    var v=document.createElement("button");v.type="button";v.className="ficha-volver";v.textContent="← Volver a la lista";v.addEventListener("click",function(){ver(-1,true);});
    s.insertBefore(v,s.firstChild);
    var pie=document.createElement("div");pie.className="ficha-pie";
    function boton(j,txt,cls){var b=document.createElement("button");b.type="button";b.className=cls;b.textContent=txt;b.addEventListener("click",function(){ver(j,true);});pie.appendChild(b);}
    if(i>0)boton(i-1,"← Anterior: "+secs[i-1].getAttribute("data-nombre"),"ant");
    if(i<secs.length-1)boton(i+1,"Siguiente: "+secs[i+1].getAttribute("data-nombre")+" →","sig");
    boton(-1,"← Volver a la lista","volver");
    s.appendChild(pie);
  });
  function ir(el,margen){var y=el.getBoundingClientRect().top+(window.pageYOffset||0)-(margen||14);try{window.scrollTo({top:y,behavior:"auto"});}catch(e){window.scrollTo(0,y);}}
  function ver(i,mover){
    secs.forEach(function(s,k){if(k===i){s.removeAttribute("hidden");}else{s.setAttribute("hidden","");}});
    fuera.forEach(function(el){if(i>=0){el.setAttribute("hidden","");}else{el.removeAttribute("hidden");}});
    bots.forEach(function(b,k){if(k===i){b.setAttribute("aria-current","true");}else{b.removeAttribute("aria-current");}});
    if(mover){
      try{history.replaceState(null,"",i<0?location.pathname+location.search:"#"+secs[i].id);}catch(e){}
      if(i<0){var h=lista.previousElementSibling;while(h&&!/^H[23]$/.test(h.tagName))h=h.previousElementSibling;ir(h||lista);}
      else{var art=document.querySelector("h1")||secs[i];ir(art,10);}
    }
  }
  function deHash(){
    var id="";try{id=decodeURIComponent(location.hash.slice(1));}catch(e){}
    if(!id)return -1;
    for(var i=0;i<secs.length;i++){if(secs[i].id===id)return i;var el=document.getElementById(id);if(el&&secs[i].contains(el))return i;}
    return -1;
  }
  var ini=deHash();ver(ini,false);
  if(ini>=0)setTimeout(function(){ir(document.querySelector("h1")||secs[ini],10);},120);
  window.addEventListener("hashchange",function(){var i=deHash();if(i>=0)ver(i,true);});
})();

/* Investigaciones por pasos (11 dic. 2026; idea de Grok aceptada: «al elegir un tema, mostrar solo sus investigaciones»):
   primero se ven solo los botones de los temas; al tocar uno se ve solo ese tema, con «← Volver a los temas» arriba y abajo.
   Sin JavaScript se ve todo seguido. Un enlace con # a un tema o a una guía lo abre solo. */
(function(){
  var hub=document.querySelector(".imp-hub"),nav=hub&&hub.querySelector(".inv-nav");
  if(!nav)return;
  var grupos=[].slice.call(hub.querySelectorAll(".inv-g, .imp-guias"));
  if(!grupos.length)return;
  var fuera=[].slice.call(hub.children).filter(function(el){return grupos.indexOf(el)<0&&!el.classList.contains("sec-hero");});
  grupos.forEach(function(g){
    ["afterbegin","beforeend"].forEach(function(pos){
      var b=document.createElement("button");b.type="button";b.className="ficha-volver inv-volver";b.textContent="← Volver a los temas";
      b.addEventListener("click",function(){ver(null,true);});g.insertAdjacentElement(pos,b);
    });
  });
  function ir(el){var y=el.getBoundingClientRect().top+(window.pageYOffset||0)-14;try{window.scrollTo({top:y,behavior:"auto"});}catch(e){window.scrollTo(0,y);}}
  function ver(g,mover,dentro){
    grupos.forEach(function(x){if(x===g){x.removeAttribute("hidden");}else{x.setAttribute("hidden","");}});
    fuera.forEach(function(el){if(g){el.setAttribute("hidden","");}else{el.removeAttribute("hidden");}});
    if(mover){try{history.replaceState(null,"",g?"#"+(dentro&&dentro.id?dentro.id:g.id):location.pathname+location.search);}catch(e){}
      ir(dentro||hub.querySelector("h1")||hub);}
  }
  function deHash(){
    var id="";try{id=decodeURIComponent(location.hash.slice(1));}catch(e){}
    if(!id)return null;var el=document.getElementById(id);if(!el)return null;
    for(var i=0;i<grupos.length;i++){if(grupos[i]===el)return [grupos[i],null];if(grupos[i].contains(el))return [grupos[i],el];}
    return null;
  }
  nav.addEventListener("click",function(e){
    var a=e.target.closest&&e.target.closest("a[href^='#']");if(!a)return;
    var g=document.getElementById(a.getAttribute("href").slice(1));if(!g||grupos.indexOf(g)<0)return;
    e.preventDefault();ver(g,true);
  });
  var h=deHash();ver(h?h[0]:null,false);
  if(h)setTimeout(function(){ir(h[1]||hub.querySelector("h1")||hub);},120);
  window.addEventListener("hashchange",function(){var x=deHash();if(x)ver(x[0],true,x[1]);});
})();
