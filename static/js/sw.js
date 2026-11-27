/* Minimal offline shell: cache the app shell, never cache answer-bearing API
   payloads. API requests go network-first; cached pages fall back offline. */
const CACHE = "deutsch-bot-v2";
const MEDIA_CACHE = "deutsch-media-v1";
const MEDIA_PATTERN = /\.(mp3|m4a|ogg|wav)$/i;
const MEDIA_CACHE_LIMIT = 40;
const SHELL = [
  "/static/css/redesign.css",
  "/static/css/app.min.css",
  "/static/js/app.js",
  "/static/fonts/Vazirmatn-Variable.woff2",
  "/static/icons/ui.svg",
  "/static/offline.html",
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((key) => key !== CACHE && key !== MEDIA_CACHE).map((key) => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (url.pathname.startsWith("/api/")) {
    event.respondWith(fetch(request));
    return;
  }

  if (url.pathname.startsWith("/media/") && MEDIA_PATTERN.test(url.pathname)) {
    event.respondWith(
      caches.open(MEDIA_CACHE).then(async (cache) => {
        const cached = await cache.match(request);
        if (cached) return cached;
        const response = await fetch(request);
        if (response.ok) {
          await cache.put(request, response.clone());
          const keys = await cache.keys();
          if (keys.length > MEDIA_CACHE_LIMIT) {
            await cache.delete(keys[0]);
          }
        }
        return response;
      }).catch(() => new Response("", { status: 504, statusText: "media unavailable offline" }))
    );
    return;
  }

  event.respondWith(
    fetch(request)
      .then((response) => {
        if (response.ok && url.pathname.startsWith("/static/")) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(request, copy));
        }
        return response;
      })
      .catch(() =>
        caches.match(request).then((cached) => cached || caches.match("/static/offline.html"))
      )
  );
});
