// Sky & Submarine 3D (2P) combined PWA: cache-first, refreshed in the background.
// Each page is cached under its own path (ignoreSearch), so sky.html / sub.html / index.html never overwrite each other
// and ?room=CODE links still resolve offline.
const CACHE = 'fairable-sky-and-submarine-2p-v3';
const PREFIX = 'fairable-sky-and-submarine-2p-';
const FILES = ['./', './index.html', './sky.html', './sub.html', './manifest.json', './icon-192.png', './icon-512.png'];
self.addEventListener('install', (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith(PREFIX) && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.href.startsWith(self.registration.scope)) return;
  e.respondWith(caches.open(CACHE).then(async (c) => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    const net = fetch(e.request).then((r) => { if (r.ok && !u.search) c.put(e.request, r.clone()); else if (r.ok) c.put(u.origin + u.pathname, r.clone()); return r; });
    if (hit) { e.waitUntil(net.catch(() => {})); return hit; }
    try { return await net; } catch (err) {
      if (e.request.mode === 'navigate') { const idx = await c.match('./index.html'); if (idx) return idx; }
      throw err;
    }
  }));
});
