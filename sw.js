// Abre na hora, com a cópia guardada, e busca a versão nova por trás: ela aparece na abertura seguinte.
// (Antes buscava na internet primeiro; com 4G fraco, o app ficava parado no ícone até baixar tudo.)
// O Mustimer mora no mesmo endereço (12tons.github.io) e divide o espaço de cache:
// aqui só se apagam caches que começam com PREFIXO.
const PREFIXO = 'sorteador-';
const CACHE = PREFIXO + 'v4';
const PAGINA = './';
const ARQUIVOS = [PAGINA, './manifest.json', './icon2-192.png', './icon2-512.png', './icon2-apple-180.png'];
const urlDe = (x) => new URL(x, self.registration.scope).href;

const limpar = () => caches.keys().then((nomes) =>
  Promise.all(nomes.filter((n) => n.startsWith(PREFIXO) && n !== CACHE).map((n) => caches.delete(n))));

self.addEventListener('install', (event) => {
  // "reload" evita guardar uma cópia velha que ainda esteja no navegador
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(ARQUIVOS.map((a) => new Request(a, { cache: 'reload' })))));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(limpar().then(() => self.clients.claim()));
});

self.addEventListener('fetch', (event) => {
  const req = event.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  url.search = url.hash = '';
  const ehPagina = url.href === urlDe(PAGINA) || url.href === urlDe('./index.html');
  const chave = ehPagina ? urlDe(PAGINA) : url.href;
  if (!ehPagina && !ARQUIVOS.some((a) => urlDe(a) === chave)) return;   // o resto segue o caminho normal

  // "no-cache" pergunta ao servidor se mudou: quando não mudou, quase não gasta internet
  const daRede = fetch(chave, { cache: 'no-cache' }).then(async (resp) => {
    if (resp.status === 200) await (await caches.open(CACHE)).put(chave, resp.clone());
    return resp;
  });
  event.waitUntil(daRede.catch(() => {}));
  // Repete a limpeza: a versão antiga pode recriar a cópia dela ao terminar um pedido atrasado
  if (ehPagina) event.waitUntil(limpar());
  event.respondWith(caches.open(CACHE).then((c) => c.match(chave)).then((guardado) => guardado || daRede));
});
