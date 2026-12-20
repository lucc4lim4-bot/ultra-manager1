// Ultra Manager: works offline once opened. The game files come from the cache at once and are refreshed in the
// background, so a new version is used from the next time the game is opened.
const CACHE = 'um-app-v100';
const CORE = ['./', './index.html', './app.js', './three.min.js', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png',
  './data/era2016.json', './data/era2021.json', './data/era2026.json', './data/store.json', './data/transfers.json'];
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => Promise.all(CORE.map((u) => c.add(u).catch(() => null)))).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (/\/data\/transfers\.json$/.test(new URL(req.url).pathname)) { // real transfers: always the newest list when online
    e.respondWith(caches.open(CACHE).then(async (c) => { try { const r = await fetch(req, { cache: 'no-store' }); if (r && r.ok) { c.put(req, r.clone()); return r; } } catch (err) { /* offline */ } return (await c.match(req, { ignoreSearch: true })) || new Response('{"ver":"","list":[]}', { headers: { 'Content-Type': 'application/json' } }); }));
    return;
  }
  e.respondWith(caches.open(CACHE).then(async (c) => {
    const hit = await c.match(req, { ignoreSearch: true });
    const net = fetch(req).then((r) => { if (r && r.ok) c.put(req, r.clone()); return r; }).catch(() => null);
    return hit || (await net) || new Response('Sem conexão', { status: 503 });
  }));
});
