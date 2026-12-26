// Uso offline. Busca na internet primeiro; sem internet, usa a cópia guardada.
// O Mustimer mora no mesmo endereço (12tons.github.io) e divide o espaço de cache:
// aqui só se apagam caches que começam com PREFIXO.
const PREFIXO = 'sorteador-';
const CACHE = PREFIXO + 'v2';
const ARQUIVOS = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(ARQUIVOS)));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((nomes) => Promise.all(nomes.filter((n) => n.startsWith(PREFIXO) && n !== CACHE).map((n) => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;

  event.respondWith((async () => {
    try {
      const resp = await fetch(req);
      if (resp.status === 200) {
        const copia = resp.clone();
        event.waitUntil(caches.open(CACHE).then((c) => c.put(req, copia)));
      }
      return resp;
    } catch (erro) {
      const cache = await caches.open(CACHE);
      const guardado = await cache.match(req, { ignoreSearch: true });
      if (guardado) return guardado;
      if (req.mode === 'navigate') return (await cache.match('./index.html')) || Response.error();
      return Response.error();
    }
  })());
});
