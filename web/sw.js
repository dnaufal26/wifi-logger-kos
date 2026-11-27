const CACHE_PREFIX = "pts-kost-wifi-";
const CACHE = CACHE_PREFIX + "2";
const HOME = "/";
const ASSETS = ["/style.css?v=2", "/cek.js?v=1"];

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll([HOME, ...ASSETS].map((url) => new Request(url, { cache: "reload" })));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE)
      .map((key) => caches.delete(key)));
    await self.clients.claim();
  })());
});

async function openHome(request) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 2200);
  try {
    const live = await fetch(request, { signal: controller.signal });
    if (live.ok) return live;
  } catch {
    // Halaman tetap tersedia dari cache ketika jaringan terputus.
  } finally {
    clearTimeout(timer);
  }
  const cache = await caches.open(CACHE);
  return (await cache.match(HOME)) || Response.error();
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== self.location.origin) return;

  if (request.mode === "navigate" && (url.pathname === HOME || url.pathname === "/index.html")) {
    event.respondWith(openHome(request));
  } else if (ASSETS.includes(url.pathname + url.search)) {
    event.respondWith(caches.open(CACHE).then(async (cache) => (await cache.match(request)) || fetch(request)));
  }
  // Probe jaringan tidak dilayani dari cache.
});
