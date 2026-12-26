// Sky & Submarine 3D (2P) combined PWA: network-first with instant cache fallback.
// Online players always get the newest build on the very first load; offline play still works from the cache.
// Each page is cached under its own path (ignoreSearch), so sky.html / sub.html / index.html never overwrite each other
// and ?room=CODE links still resolve offline.
const CACHE = 'fairable-sky-and-submarine-2p-v10';
const PREFIX = 'fairable-sky-and-submarine-2p-';
const FILES = ['./', './index.html', './sky.html', './sub.html', './manifest.json', './icon-192.png', './icon-512.png'];
self.addEventListener('install', (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith(PREFIX) && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.href.startsWith(self.registration.scope)) return;
  e.respondWith(caches.open(CACHE).then(async (c) => {
    const key = u.origin + u.pathname;
    try {
      const r = await fetch(e.request, { cache: 'no-cache' });
      if (r && r.ok) { const cp = r.clone(); e.waitUntil(c.put(key, cp).catch(() => {})); return r; }
      const hit = await c.match(e.request, { ignoreSearch: true });
      return hit || r;
    } catch (err) {
      const hit = (await c.match(e.request, { ignoreSearch: true })) || (await c.match(key)) || (e.request.mode === 'navigate' ? await c.match('./index.html') : null);
      if (hit) return hit;
      throw err;
    }
  }));
});
