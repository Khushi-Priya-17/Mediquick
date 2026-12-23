const CACHE_NAME = 'mediquick-static-v1';
const STATIC_ASSETS = [
  '/',
  '/static/css/mediquick.css',
  '/static/js/mediquick.js',
  '/static/manifest.json'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(STATIC_ASSETS);
    })
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys.map((key) => {
          if (key !== CACHE_NAME) {
            return caches.delete(key);
          }
        })
      );
    })
  );
  self.clients.claim();
});

// Cache only static assets (CSS, JS, fonts, images). Never cache private data or media documents!
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);

  // Skip non-GET and sensitive endpoints
  if (event.request.method !== 'GET' || url.pathname.startsWith('/media/') || url.pathname.includes('/records/download/')) {
    return;
  }

  // Network first with cache fallback for static assets
  if (url.pathname.startsWith('/static/')) {
    event.respondWith(
      caches.match(event.request).then((cached) => {
        return cached || fetch(event.request).then((response) => {
          if (response.status === 200) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
          }
          return response;
        });
      })
    );
  }
});
