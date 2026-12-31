const C = "mesa-rp-v3";
const CORE = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./bergamot-worker.js"];
self.addEventListener("install", e => { e.waitUntil(caches.open(C).then(c => c.addAll(CORE))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("mesa-rp-") && x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url); const same = u.origin === location.origin; const font = /(^|\.)fonts\.(googleapis|gstatic)\.com$/.test(u.hostname) || (u.hostname === "cdn.jsdelivr.net" && u.pathname.includes("bergamot-translator"));
  if (!same && !font) return;
  if (same && r.mode === "navigate") {
    /* cada página no próprio endereço, e só se veio certa; rede parada há 4 s usa a cópia e atualiza por trás */
    const home = u.pathname === new URL("./", self.registration.scope).pathname || u.pathname === new URL("./index.html", self.registration.scope).pathname;
    const key = home ? "./index.html" : u.origin + u.pathname, old = () => caches.open(C).then(c => c.match(key));
    const net = fetch(r).then(async res => { if (res.ok && !res.redirected) { const cp = res.clone(); try { await (await caches.open(C)).put(key, cp); } catch {} } return res; });
    e.waitUntil(net.catch(() => {}));
    e.respondWith(new Promise((done, fail) => {
      const t = setTimeout(() => old().then(c => c && done(c)), 4000);
      net.then(res => { clearTimeout(t); if (res.status >= 400) old().then(c => done(c || res)); else done(res); }, err => { clearTimeout(t); old().then(c => c ? done(c) : fail(err)); });
    }));
    return;
  }
  e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok || res.type === "opaque") { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; })));
});
