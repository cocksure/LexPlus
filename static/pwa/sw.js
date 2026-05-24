// LexPlus Service Worker — v2 (network-first for HTML)
const CACHE_NAME = 'lexplus-v2';

// Только статические ресурсы кешируются
const STATIC_ONLY = [
  '/static/css/main.css',
  '/static/js/main.js',
  '/static/pwa/manifest.json',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(STATIC_ONLY))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  // Удаляем ВСЕ старые кеши (включая lexplus-v1)
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.map(k => {
        console.log('[SW] Deleting old cache:', k);
        return caches.delete(k);
      }))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const url = event.request.url;

  // API и non-GET — не трогаем
  if (event.request.method !== 'GET') return;
  if (url.includes('/api/')) return;
  if (url.includes('/admin/')) return;

  // HTML страницы — ВСЕГДА с сети (network-first, без кеша)
  const isHTML = event.request.headers.get('accept')?.includes('text/html');
  if (isHTML) {
    event.respondWith(fetch(event.request));
    return;
  }

  // Статика — cache-first
  if (url.includes('/static/')) {
    event.respondWith(
      caches.match(event.request).then(cached =>
        cached || fetch(event.request).then(response => {
          if (response.ok) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then(c => c.put(event.request, clone));
          }
          return response;
        })
      )
    );
    return;
  }

  // Всё остальное — с сети
  event.respondWith(fetch(event.request));
});