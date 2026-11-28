/* Cache only the public app shell. Study pages, answers and private media
   always go through normal, authenticated requests to the origin. */
const CACHE = "deutsch-shell-v5";
const OFFLINE = "/static/offline.html";
const SHELL = [
  "/static/css/redesign.css",
  "/static/css/app.min.css",
  "/static/css/learning-v2.css",
  "/static/css/study-ui.css",
  "/static/js/app.js?v=5",
  "/static/js/speaking-recorder.js",
  "/static/js/install.js",
  "/static/fonts/Vazirmatn-Variable.woff2",
  "/static/icons/ui.svg",
  "/static/images/berlin-tram.webp",
  OFFLINE,
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE)
    .then((cache) => cache.addAll(SHELL.map((path) => new Request(path, { cache: "reload" }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys
      .filter((key) => key !== CACHE && /^deutsch-(?:shell|bot|media)-v\d+$/.test(key))
      .map((key) => caches.delete(key))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith(fetch(request).catch(async () => {
      const cache = await caches.open(CACHE);
      return (await cache.match(OFFLINE)) || Response.error();
    }));
  } else if (SHELL.includes(url.pathname + url.search)) {
    event.respondWith(fetch(request).catch(async () => {
      const cache = await caches.open(CACHE);
      return (await cache.match(request)) || Response.error();
    }));
  }
});
