// Funguje bez signalu: najprv z telefonu, na pozadi sa stiahne nova verzia.
const C = 'svah-2';
const FILES = ['./', 'index.html', 'style.css', 'app.js', 'core.js', 'store.js', 'draw.js', 'scene.js', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('svah-') && x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || !e.request.url.startsWith(self.registration.scope)) return;
  const net = caches.open(C).then(async c => { const r = await fetch(e.request, { cache: 'no-cache' }); if (r.ok) await c.put(e.request, r.clone()); return r; });
  e.waitUntil(net.catch(() => {}));
  e.respondWith(caches.open(C).then(c => c.match(e.request, { ignoreSearch: true })).then(r => r || net));
});
