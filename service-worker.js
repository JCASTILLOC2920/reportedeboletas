const CACHE_NAME = 'jcpathlab-boletas-v20261215_fix2';
const ASSETS = [
  './',
  './index.html',
  './antigravity.css',
  './antigravity.js',
  './dexie.min.js',
  './qrcode.min.js',
  './jspdf.umd.min.js',
  './css/all.min.css',
  './clinicas.json',
  './manifest.json'
];

// InstalaciÃ³n: Cachear archivos crÃ­ticos para soberanÃ­a 100% offline
self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS))
  );
});

// ActivaciÃ³n: Limpiar cachÃ©s antiguas
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))
      );
    }).then(() => self.clients.claim())
  );
});

// Estrategia Network-First con fallback a cachÃ© local soberano
self.addEventListener('fetch', (event) => {
  event.respondWith(
    fetch(event.request).catch(() => {
      return caches.match(event.request);
    })
  );
});
