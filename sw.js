// Service worker simples: sempre busca a versão nova; sem internet, usa a última cópia salva.
const CACHE = 'wpa-v10-bt-scout-google-play';
self.addEventListener('install', (e) => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  e.respondWith(fetch(r).then((resp) => {
    const copia = resp.clone();
    caches.open(CACHE).then((c) => c.put(r, copia));
    return resp;
  }).catch(() => caches.match(r).then((c) => c || caches.match('/'))));
});
