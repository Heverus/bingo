/* Bingo da Família — service worker
   Casca do app em cache: depois do primeiro carregamento funciona 100% offline.
   Não há CDN, não há requisição externa, nada de dados do usuário. */
const VERSAO = 'bingo-v1-1';
const CASCA = [
  './', './index.html', './manifest.webmanifest', './privacidade.html',
  './icons/icon-192.png', './icons/icon-512.png', './icons/maskable-512.png',
  './icons/apple-touch-icon.png', './og-image.jpg'
];

self.addEventListener('install', ev => {
  ev.waitUntil(caches.open(VERSAO).then(c => c.addAll(CASCA)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', ev => {
  ev.waitUntil((async () => {
    const nomes = await caches.keys();
    await Promise.all(nomes.filter(n => n !== VERSAO).map(n => caches.delete(n)));
    await self.clients.claim();
  })());
});

async function redePrimeiro(req, fallback){
  try{
    const r = await fetch(req);
    if(r && r.ok){ const c = await caches.open(VERSAO); c.put(req, r.clone()); }
    return r;
  }catch(e){
    const c = await caches.open(VERSAO);
    return (await c.match(req)) || (await c.match(fallback)) || Response.error();
  }
}

self.addEventListener('fetch', ev => {
  const req = ev.request;
  if(req.method !== 'GET') return;
  const url = new URL(req.url);
  if(url.origin !== location.origin) return;

  if(req.mode === 'navigate'){
    ev.respondWith(redePrimeiro(req, './index.html'));
    return;
  }
  ev.respondWith((async () => {
    const c = await caches.open(VERSAO);
    const guardado = await c.match(req);
    if(guardado) return guardado;
    const r = await fetch(req);
    if(r && r.ok) c.put(req, r.clone());
    return r;
  })());
});
